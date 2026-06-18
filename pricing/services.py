from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from catalog.models import ProductVariant
from core.utils import get_site_setting

from .models import Campaign, Coupon, CouponRedemption, DiscountType


def money(value):
    if value is None:
        value = Decimal("0.00")

    if not isinstance(value, Decimal):
        value = Decimal(str(value))

    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_variant_base_price(variant):
    if variant.sale_price is not None and variant.sale_price < variant.regular_price:
        return money(variant.sale_price)

    return money(variant.regular_price)


def calculate_discount(amount, discount_type, discount_value, max_discount_amount=None):
    amount = money(amount)
    discount_value = money(discount_value)

    if amount <= 0:
        return money(0)

    if discount_type == DiscountType.PERCENTAGE:
        discount = amount * discount_value / Decimal("100.00")
    elif discount_type == DiscountType.FIXED:
        discount = discount_value
    elif discount_type == DiscountType.FREE_SHIPPING:
        discount = money(0)
    else:
        discount = money(0)

    if max_discount_amount is not None:
        discount = min(discount, money(max_discount_amount))

    discount = min(discount, amount)

    return money(discount)


def live_start_filter(now):
    return Q(starts_at__isnull=True) | Q(starts_at__lte=now)


def live_end_filter(now):
    return Q(ends_at__isnull=True) | Q(ends_at__gte=now)


def get_active_campaigns():
    now = timezone.now()

    return (
        Campaign.objects.filter(is_active=True)
        .filter(live_start_filter(now), live_end_filter(now))
        .prefetch_related(
            "products",
            "categories",
            "collections",
        )
        .order_by("-priority", "-created_at")
    )


def campaign_applies_to_variant(campaign, variant):
    product = variant.product
    category = product.category

    has_product_rules = campaign.products.exists()
    has_category_rules = campaign.categories.exists()
    has_collection_rules = campaign.collections.exists()

    if not has_product_rules and not has_category_rules and not has_collection_rules:
        return True

    if has_product_rules and campaign.products.filter(pk=product.pk).exists():
        return True

    if has_category_rules and campaign.categories.filter(pk=category.pk).exists():
        return True

    if has_collection_rules and campaign.collections.filter(products=product).exists():
        return True

    return False


def coupon_applies_to_variant(coupon, variant):
    product = variant.product
    category = product.category

    has_product_rules = coupon.products.exists()
    has_category_rules = coupon.categories.exists()
    has_collection_rules = coupon.collections.exists()

    if not has_product_rules and not has_category_rules and not has_collection_rules:
        return True

    if has_product_rules and coupon.products.filter(pk=product.pk).exists():
        return True

    if has_category_rules and coupon.categories.filter(pk=category.pk).exists():
        return True

    if has_collection_rules and coupon.collections.filter(products=product).exists():
        return True

    return False


def get_best_campaign_for_variant(variant, line_subtotal):
    best_campaign = None
    best_discount = money(0)

    for campaign in get_active_campaigns():
        if campaign.discount_type == DiscountType.FREE_SHIPPING:
            continue

        if not campaign_applies_to_variant(campaign, variant):
            continue

        discount = calculate_discount(
            amount=line_subtotal,
            discount_type=campaign.discount_type,
            discount_value=campaign.discount_value,
            max_discount_amount=campaign.max_discount_amount,
        )

        if discount > best_discount:
            best_discount = discount
            best_campaign = campaign

    return best_campaign, best_discount


def get_coupon_by_code(code):
    if not code:
        return None

    return Coupon.objects.filter(code=code.strip().upper()).first()


def validate_coupon(coupon, subtotal, user=None):
    if coupon is None:
        raise ValidationError("Coupon not found.")

    subtotal = money(subtotal)

    if not coupon.is_active:
        raise ValidationError("This coupon is not active.")

    now = timezone.now()

    if coupon.starts_at and coupon.starts_at > now:
        raise ValidationError("This coupon has not started yet.")

    if coupon.ends_at and coupon.ends_at < now:
        raise ValidationError("This coupon has expired.")

    if subtotal < money(coupon.minimum_order_amount):
        raise ValidationError(
            f"Minimum order amount for this coupon is {money(coupon.minimum_order_amount)}."
        )

    if coupon.usage_limit is not None:
        used_count = coupon.redemptions.count()

        if used_count >= coupon.usage_limit:
            raise ValidationError("This coupon usage limit has been reached.")

    if user is not None and getattr(user, "is_authenticated", False):
        if coupon.per_user_limit is not None:
            user_used_count = coupon.redemptions.filter(user=user).count()

            if user_used_count >= coupon.per_user_limit:
                raise ValidationError("You have already used this coupon maximum times.")

    return True


def get_default_delivery_fee():
    site_setting = get_site_setting()

    if site_setting.free_delivery_enabled:
        return money(0)

    return money(site_setting.default_delivery_fee)


def calculate_cart_quote(cart_items, coupon_code=None, user=None, delivery_fee=None):
    """
    Input format:
    [
        {"variant_id": 1, "quantity": 2},
        {"variant_id": 3, "quantity": 1}
    ]

    Return:
    {
        "lines": [...],
        "subtotal": Decimal,
        "campaign_discount": Decimal,
        "coupon": Coupon or None,
        "coupon_code": str,
        "coupon_discount": Decimal,
        "coupon_error": str,
        "delivery_fee": Decimal,
        "shipping_discount": Decimal,
        "payable_delivery_fee": Decimal,
        "total_discount": Decimal,
        "total": Decimal,
    }
    """
    lines = []
    subtotal = money(0)
    campaign_discount = money(0)

    if cart_items is None:
        cart_items = []

    for item in cart_items:
        variant_id = item.get("variant_id")
        quantity = item.get("quantity", 1)

        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            quantity = 1

        if quantity <= 0:
            quantity = 1

        variant = (
            ProductVariant.objects.select_related(
                "product",
                "product__category",
            )
            .filter(pk=variant_id, is_active=True, product__is_active=True)
            .first()
        )

        if variant is None:
            continue

        unit_price = get_variant_base_price(variant)
        line_subtotal = money(unit_price * quantity)

        best_campaign, line_campaign_discount = get_best_campaign_for_variant(
            variant=variant,
            line_subtotal=line_subtotal,
        )

        line_total = money(line_subtotal - line_campaign_discount)

        subtotal += line_subtotal
        campaign_discount += line_campaign_discount

        lines.append(
            {
                "variant": variant,
                "variant_id": variant.id,
                "sku": variant.sku,
                "product_name": variant.product.name,
                "variant_name": variant.name,
                "quantity": quantity,
                "unit_price": unit_price,
                "line_subtotal": line_subtotal,
                "campaign": best_campaign,
                "campaign_discount": line_campaign_discount,
                "line_total": line_total,
            }
        )

    subtotal = money(subtotal)
    campaign_discount = money(campaign_discount)

    after_campaign_subtotal = money(subtotal - campaign_discount)

    coupon = None
    coupon_discount = money(0)
    coupon_error = ""
    shipping_discount = money(0)

    coupon_code_clean = coupon_code.strip().upper() if coupon_code else ""

    if coupon_code_clean:
        coupon = get_coupon_by_code(coupon_code_clean)

        try:
            validate_coupon(coupon, after_campaign_subtotal, user=user)

            applicable_subtotal = money(0)

            for line in lines:
                if coupon_applies_to_variant(coupon, line["variant"]):
                    applicable_subtotal += line["line_total"]

            applicable_subtotal = money(applicable_subtotal)

            if applicable_subtotal <= 0 and coupon.discount_type != DiscountType.FREE_SHIPPING:
                raise ValidationError("This coupon does not apply to selected products.")

            if coupon.discount_type == DiscountType.FREE_SHIPPING:
                coupon_discount = money(0)
            else:
                coupon_discount = calculate_discount(
                    amount=applicable_subtotal,
                    discount_type=coupon.discount_type,
                    discount_value=coupon.discount_value,
                    max_discount_amount=coupon.max_discount_amount,
                )

        except ValidationError as error:
            coupon = None
            coupon_discount = money(0)

            if hasattr(error, "messages"):
                coupon_error = error.messages[0]
            else:
                coupon_error = str(error)

    if delivery_fee is None:
        delivery_fee = get_default_delivery_fee()
    else:
        delivery_fee = money(delivery_fee)

    if coupon and coupon.discount_type == DiscountType.FREE_SHIPPING:
        shipping_discount = delivery_fee

    payable_delivery_fee = money(max(delivery_fee - shipping_discount, money(0)))

    total_discount = money(campaign_discount + coupon_discount + shipping_discount)

    total = money(subtotal - campaign_discount - coupon_discount + payable_delivery_fee)

    if total < 0:
        total = money(0)

    return {
        "lines": lines,
        "subtotal": subtotal,
        "campaign_discount": campaign_discount,
        "coupon": coupon,
        "coupon_code": coupon.code if coupon else coupon_code_clean,
        "coupon_discount": coupon_discount,
        "coupon_error": coupon_error,
        "delivery_fee": delivery_fee,
        "shipping_discount": shipping_discount,
        "payable_delivery_fee": payable_delivery_fee,
        "total_discount": total_discount,
        "total": total,
    }


def create_coupon_redemption(
    coupon,
    user=None,
    order_reference="",
    discount_amount=0,
):
    if coupon is None:
        raise ValidationError("Coupon is required for redemption.")

    if user is not None and not getattr(user, "is_authenticated", False):
        user = None

    return CouponRedemption.objects.create(
        coupon=coupon,
        user=user,
        order_reference=order_reference or "",
        discount_amount=money(discount_amount),
    )