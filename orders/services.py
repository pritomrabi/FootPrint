import logging

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from cart.services import clear_cart, get_cart_coupon_code, get_cart_items
from inventory.services import (
    confirm_stock_deduction,
    release_stock,
    reserve_stock,
)
from notifications.services import notify_order_placed, notify_order_status_changed
from pricing.services import (
    calculate_cart_quote,
    create_coupon_redemption,
    money,
)

from .models import Order, OrderAddress, OrderItem, OrderStatusHistory


logger = logging.getLogger(__name__)


def safe_notify_order_placed(order, user=None):
    try:
        notify_order_placed(order, user=user)
    except Exception as error:
        logger.exception(
            "Order placed notification failed for %s: %s",
            order.order_number,
            error,
        )


def safe_notify_order_status_changed(order, old_status="", new_status="", user=None):
    try:
        notify_order_status_changed(
            order=order,
            old_status=old_status,
            new_status=new_status,
            user=user,
        )
    except Exception as error:
        logger.exception(
            "Order status notification failed for %s: %s",
            order.order_number,
            error,
        )


def generate_order_number():
    today = timezone.now().strftime("%Y%m%d")
    prefix = f"BUN-{today}"

    last_order = (
        Order.objects.filter(order_number__startswith=prefix)
        .order_by("-id")
        .first()
    )

    if not last_order:
        return f"{prefix}-000001"

    try:
        last_serial = int(last_order.order_number.split("-")[-1])
    except (TypeError, ValueError):
        last_serial = 0

    next_serial = last_serial + 1

    return f"{prefix}-{next_serial:06d}"


def get_order_image_url(variant):
    if variant and variant.image:
        return variant.image.url

    product = variant.product if variant else None

    if product and product.primary_image:
        return product.primary_image.url

    return ""


def create_order_items_from_quote(order, quote):
    created_items = []

    lines = quote.get("lines", [])

    total_coupon_discount = money(quote.get("coupon_discount", 0))
    after_campaign_subtotal = money(
        quote.get("subtotal", 0) - quote.get("campaign_discount", 0)
    )

    for line in lines:
        variant = line["variant"]
        product = variant.product

        line_total_after_campaign = money(line["line_total"])
        line_coupon_discount = money(0)

        if total_coupon_discount > 0 and after_campaign_subtotal > 0:
            line_coupon_discount = money(
                total_coupon_discount
                * line_total_after_campaign
                / after_campaign_subtotal
            )

        campaign = line.get("campaign")
        campaign_code = campaign.code if campaign else ""

        final_line_total = money(line_total_after_campaign - line_coupon_discount)

        item = OrderItem.objects.create(
            order=order,
            product=product,
            variant=variant,
            product_name=line["product_name"],
            variant_name=line["variant_name"],
            sku=line["sku"],
            image_url=get_order_image_url(variant),
            quantity=line["quantity"],
            unit_price=line["unit_price"],
            line_subtotal=line["line_subtotal"],
            campaign_code=campaign_code,
            campaign_discount=line["campaign_discount"],
            coupon_discount=line_coupon_discount,
            line_total=final_line_total,
        )

        created_items.append(item)

    return created_items


def create_status_history(order, old_status="", new_status="", user=None, message=""):
    if user is not None and not getattr(user, "is_authenticated", False):
        user = None

    return OrderStatusHistory.objects.create(
        order=order,
        old_status=old_status or "",
        new_status=new_status or order.status,
        changed_by=user,
        message=message or "",
    )


@transaction.atomic
def create_order_from_cart(request, form_data):
    cart_items = get_cart_items(request)

    if not cart_items:
        raise ValidationError("Cart is empty.")

    quote_items = [
        {
            "variant_id": item["variant_id"],
            "quantity": item["quantity"],
        }
        for item in cart_items
    ]

    user = request.user if getattr(request.user, "is_authenticated", False) else None

    quote = calculate_cart_quote(
        cart_items=quote_items,
        coupon_code=get_cart_coupon_code(request),
        user=user,
    )

    if not quote.get("lines"):
        raise ValidationError("No valid cart item found.")

    if quote.get("coupon_error"):
        raise ValidationError(quote["coupon_error"])

    payment_method = form_data.get("payment_method") or Order.PaymentMethod.COD

    if payment_method != Order.PaymentMethod.COD:
        raise ValidationError("Only Cash on Delivery is available right now.")

    reserved_items = []

    try:
        for line in quote["lines"]:
            reserve_stock(
                variant=line["variant"],
                quantity=line["quantity"],
                reference_type="order",
                reference_id="pending",
                user=user,
                reason="Stock reserved during checkout.",
            )
            reserved_items.append(line)

        order_number = generate_order_number()

        order = Order.objects.create(
            order_number=order_number,
            user=user,
            customer_name=form_data.get("full_name", "").strip(),
            customer_email=form_data.get("email", "").strip(),
            customer_phone=form_data.get("phone", "").strip(),
            status=Order.Status.PENDING,
            payment_method=Order.PaymentMethod.COD,
            payment_status=Order.PaymentStatus.UNPAID,
            coupon_code=quote.get("coupon_code", "") or "",
            subtotal=quote["subtotal"],
            campaign_discount=quote["campaign_discount"],
            coupon_discount=quote["coupon_discount"],
            delivery_fee=quote["delivery_fee"],
            shipping_discount=quote["shipping_discount"],
            total_discount=quote["total_discount"],
            total=quote["total"],
            customer_note=form_data.get("customer_note", "").strip(),
            placed_at=timezone.now(),
            confirmed_at=None,
        )

        OrderAddress.objects.create(
            order=order,
            full_name=form_data.get("full_name", "").strip(),
            phone=form_data.get("phone", "").strip(),
            email=form_data.get("email", "").strip(),
            division=form_data.get("division", "").strip(),
            city=form_data.get("city", "").strip(),
            area=form_data.get("area", "").strip(),
            address_line=form_data.get("address_line", "").strip(),
            post_code=form_data.get("post_code", "").strip(),
            delivery_note=form_data.get("delivery_note", "").strip(),
        )

        create_order_items_from_quote(order, quote)

        create_status_history(
            order=order,
            old_status="",
            new_status=order.status,
            user=user,
            message="Order created from checkout.",
        )

        # Create pending PaymentIntent for payment app audit/dashboard.
        from payments.models import PaymentIntent
        from payments.services import get_or_create_payment_intent

        get_or_create_payment_intent(
            order=order,
            gateway=PaymentIntent.Gateway.COD,
            user=user,
        )

        for line in reserved_items:
            confirm_stock_deduction(
                variant=line["variant"],
                quantity=line["quantity"],
                reference_type="order",
                reference_id=order.order_number,
                user=user,
                reason="COD order placed. Reserved stock deducted.",
            )

        if quote.get("coupon") and (
            quote.get("coupon_discount", 0) > 0
            or quote.get("shipping_discount", 0) > 0
        ):
            create_coupon_redemption(
                coupon=quote["coupon"],
                user=user,
                order_reference=order.order_number,
                discount_amount=money(
                    quote.get("coupon_discount", 0)
                    + quote.get("shipping_discount", 0)
                ),
            )

        clear_cart(request)

        transaction.on_commit(
            lambda order_id=order.pk, user_obj=user: safe_notify_order_placed(
                Order.objects.get(pk=order_id),
                user=user_obj,
            )
        )

        return order

    except Exception:
        for line in reserved_items:
            try:
                release_stock(
                    variant=line["variant"],
                    quantity=line["quantity"],
                    reference_type="order",
                    reference_id="failed_checkout",
                    user=user,
                    reason="Checkout failed. Reserved stock released.",
                )
            except Exception:
                pass

        raise


@transaction.atomic
def change_order_status(order, new_status, user=None, message=""):
    old_status = order.status

    if old_status == new_status:
        return order

    order.status = new_status

    if new_status == Order.Status.CONFIRMED and not order.confirmed_at:
        order.confirmed_at = timezone.now()

    if new_status == Order.Status.CANCELLED and not order.cancelled_at:
        order.cancelled_at = timezone.now()

    order.save(update_fields=["status", "confirmed_at", "cancelled_at", "updated_at"])

    create_status_history(
        order=order,
        old_status=old_status,
        new_status=new_status,
        user=user,
        message=message,
    )

    transaction.on_commit(
        lambda order_id=order.pk, old=old_status, new=new_status, user_obj=user: safe_notify_order_status_changed(
            Order.objects.get(pk=order_id),
            old_status=old,
            new_status=new,
            user=user_obj,
        )
    )

    return order


@transaction.atomic
def cancel_order(order, user=None, reason=""):
    if order.status == Order.Status.DELIVERED:
        raise ValidationError("Delivered order cannot be cancelled.")

    if order.status == Order.Status.CANCELLED:
        return order

    change_order_status(
        order=order,
        new_status=Order.Status.CANCELLED,
        user=user,
        message=reason or "Order cancelled.",
    )

    return order


def get_order_by_number(order_number):
    return (
        Order.objects.select_related(
            "user",
            "address",
        )
        .prefetch_related(
            "items",
            "status_history",
        )
        .filter(order_number=order_number)
        .first()
    )


def get_customer_orders(user):
    if user is None or not getattr(user, "is_authenticated", False):
        return Order.objects.none()

    return (
        Order.objects.filter(user=user)
        .prefetch_related("items")
        .order_by("-created_at")
    )