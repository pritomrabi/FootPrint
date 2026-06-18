from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from orders.models import Order, OrderItem
from payments.models import PaymentIntent, PaymentTransaction
from pricing.models import CouponRedemption
from cart.models import Cart, CartItem
from reviews.models import ProductReview
from inventory.models import InventoryStock


def money(value):
    if value is None:
        value = Decimal("0.00")

    if not isinstance(value, Decimal):
        value = Decimal(str(value))

    return value.quantize(Decimal("0.01"))


def get_date_range(period="30d", start_date=None, end_date=None):
    now = timezone.now()

    if start_date and end_date:
        return start_date, end_date

    if period == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = now
        return start, end

    if period == "7d":
        return now - timedelta(days=7), now

    if period == "90d":
        return now - timedelta(days=90), now

    if period == "month":
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return start, now

    return now - timedelta(days=30), now


def get_orders_queryset(start_date=None, end_date=None):
    queryset = Order.objects.all()

    if start_date:
        queryset = queryset.filter(created_at__gte=start_date)

    if end_date:
        queryset = queryset.filter(created_at__lte=end_date)

    return queryset


def get_non_cancelled_orders(start_date=None, end_date=None):
    return get_orders_queryset(start_date, end_date).exclude(
        status=Order.Status.CANCELLED
    )


def get_paid_orders(start_date=None, end_date=None):
    return get_orders_queryset(start_date, end_date).filter(
        payment_status=Order.PaymentStatus.PAID
    )


def get_sales_summary(start_date=None, end_date=None):
    all_orders = get_orders_queryset(start_date, end_date)
    non_cancelled = get_non_cancelled_orders(start_date, end_date)
    paid_orders = get_paid_orders(start_date, end_date)

    order_summary = non_cancelled.aggregate(
        order_count=Count("id"),
        order_revenue=Coalesce(Sum("total"), Decimal("0.00")),
        total_discount=Coalesce(Sum("total_discount"), Decimal("0.00")),
        delivery_fee=Coalesce(Sum("delivery_fee"), Decimal("0.00")),
    )

    paid_summary = paid_orders.aggregate(
        paid_count=Count("id"),
        collected_revenue=Coalesce(Sum("total"), Decimal("0.00")),
    )

    total_orders = order_summary.get("order_count") or 0
    order_revenue = money(order_summary.get("order_revenue"))

    average_order_value = money(order_revenue / total_orders) if total_orders else money(0)

    return {
        "total_orders": all_orders.count(),
        "non_cancelled_orders": total_orders,
        "cancelled_orders": all_orders.filter(status=Order.Status.CANCELLED).count(),
        "paid_orders": paid_summary.get("paid_count") or 0,
        "order_revenue": order_revenue,
        "collected_revenue": money(paid_summary.get("collected_revenue")),
        "average_order_value": average_order_value,
        "total_discount": money(order_summary.get("total_discount")),
        "delivery_fee_collected": money(order_summary.get("delivery_fee")),
    }


def get_order_status_summary(start_date=None, end_date=None):
    rows = (
        get_orders_queryset(start_date, end_date)
        .values("status")
        .annotate(
            count=Count("id"),
            total=Coalesce(Sum("total"), Decimal("0.00")),
        )
        .order_by("status")
    )

    return list(rows)


def get_payment_status_summary(start_date=None, end_date=None):
    rows = (
        get_orders_queryset(start_date, end_date)
        .values("payment_status")
        .annotate(
            count=Count("id"),
            total=Coalesce(Sum("total"), Decimal("0.00")),
        )
        .order_by("payment_status")
    )

    return list(rows)


def get_payment_intent_summary(start_date=None, end_date=None):
    queryset = PaymentIntent.objects.all()

    if start_date:
        queryset = queryset.filter(created_at__gte=start_date)

    if end_date:
        queryset = queryset.filter(created_at__lte=end_date)

    rows = (
        queryset.values("gateway", "status")
        .annotate(
            count=Count("id"),
            amount=Coalesce(Sum("amount"), Decimal("0.00")),
        )
        .order_by("gateway", "status")
    )

    return list(rows)


def get_best_selling_products(start_date=None, end_date=None, limit=10):
    queryset = OrderItem.objects.select_related("order", "product").exclude(
        order__status=Order.Status.CANCELLED
    )

    if start_date:
        queryset = queryset.filter(order__created_at__gte=start_date)

    if end_date:
        queryset = queryset.filter(order__created_at__lte=end_date)

    return list(
        queryset.values(
            "product_id",
            "product_name",
        )
        .annotate(
            quantity_sold=Coalesce(Sum("quantity"), 0),
            revenue=Coalesce(Sum("line_total"), Decimal("0.00")),
        )
        .order_by("-quantity_sold", "-revenue")[:limit]
    )


def get_best_selling_variants(start_date=None, end_date=None, limit=10):
    queryset = OrderItem.objects.select_related("order", "product", "variant").exclude(
        order__status=Order.Status.CANCELLED
    )

    if start_date:
        queryset = queryset.filter(order__created_at__gte=start_date)

    if end_date:
        queryset = queryset.filter(order__created_at__lte=end_date)

    return list(
        queryset.values(
            "variant_id",
            "product_name",
            "variant_name",
            "sku",
        )
        .annotate(
            quantity_sold=Coalesce(Sum("quantity"), 0),
            revenue=Coalesce(Sum("line_total"), Decimal("0.00")),
        )
        .order_by("-quantity_sold", "-revenue")[:limit]
    )


def get_category_sales_summary(start_date=None, end_date=None, limit=10):
    queryset = OrderItem.objects.select_related(
        "order",
        "product",
        "product__category",
    ).exclude(order__status=Order.Status.CANCELLED)

    if start_date:
        queryset = queryset.filter(order__created_at__gte=start_date)

    if end_date:
        queryset = queryset.filter(order__created_at__lte=end_date)

    return list(
        queryset.values("product__category__name")
        .annotate(
            quantity_sold=Coalesce(Sum("quantity"), 0),
            revenue=Coalesce(Sum("line_total"), Decimal("0.00")),
        )
        .order_by("-revenue")[:limit]
    )


def get_coupon_summary(start_date=None, end_date=None):
    queryset = CouponRedemption.objects.select_related("coupon")

    if start_date:
        queryset = queryset.filter(created_at__gte=start_date)

    if end_date:
        queryset = queryset.filter(created_at__lte=end_date)

    summary = queryset.aggregate(
        total_redemptions=Count("id"),
        total_coupon_discount=Coalesce(Sum("discount_amount"), Decimal("0.00")),
    )

    top_coupons = list(
        queryset.values("coupon__code")
        .annotate(
            usage_count=Count("id"),
            discount_amount=Coalesce(Sum("discount_amount"), Decimal("0.00")),
        )
        .order_by("-usage_count", "-discount_amount")[:10]
    )

    return {
        "total_redemptions": summary.get("total_redemptions") or 0,
        "total_coupon_discount": money(summary.get("total_coupon_discount")),
        "top_coupons": top_coupons,
    }


def get_campaign_discount_summary(start_date=None, end_date=None):
    orders = get_non_cancelled_orders(start_date, end_date)

    summary = orders.aggregate(
        campaign_discount=Coalesce(Sum("campaign_discount"), Decimal("0.00")),
        coupon_discount=Coalesce(Sum("coupon_discount"), Decimal("0.00")),
        shipping_discount=Coalesce(Sum("shipping_discount"), Decimal("0.00")),
        total_discount=Coalesce(Sum("total_discount"), Decimal("0.00")),
    )

    return {
        "campaign_discount": money(summary.get("campaign_discount")),
        "coupon_discount": money(summary.get("coupon_discount")),
        "shipping_discount": money(summary.get("shipping_discount")),
        "total_discount": money(summary.get("total_discount")),
    }


def get_cart_summary(limit=10):
    active_carts = Cart.objects.filter(is_active=True).prefetch_related(
        "items",
        "items__variant",
        "items__variant__product",
    )

    cart_count = active_carts.count()
    cart_item_count = 0
    cart_value = money(0)

    for cart in active_carts:
        for item in cart.items.all():
            cart_item_count += item.quantity

            try:
                price = item.variant.current_price
            except Exception:
                price = Decimal("0.00")

            cart_value += money(price) * item.quantity

    top_cart_items = (
        CartItem.objects.select_related(
            "cart",
            "variant",
            "variant__product",
        )
        .filter(cart__is_active=True)
        .values(
            "variant_id",
            "variant__sku",
            "variant__name",
            "variant__product__name",
        )
        .annotate(quantity=Coalesce(Sum("quantity"), 0))
        .order_by("-quantity")[:limit]
    )

    return {
        "active_cart_count": cart_count,
        "cart_item_count": cart_item_count,
        "estimated_cart_value": money(cart_value),
        "top_cart_items": list(top_cart_items),
    }


def get_review_analytics():
    approved = ProductReview.objects.filter(status=ProductReview.Status.APPROVED)
    pending = ProductReview.objects.filter(status=ProductReview.Status.PENDING)

    summary = approved.aggregate(
        average_rating=Coalesce(Sum("rating"), 0),
        review_count=Count("id"),
    )

    review_count = summary.get("review_count") or 0
    rating_sum = summary.get("average_rating") or 0

    average_rating = round(float(rating_sum) / review_count, 1) if review_count else 0

    low_rated_products = list(
        approved.filter(rating__lte=2)
        .values("product__name")
        .annotate(
            low_rating_count=Count("id"),
            average_rating=Coalesce(Sum("rating"), 0),
        )
        .order_by("-low_rating_count")[:10]
    )

    return {
        "approved_reviews": review_count,
        "pending_reviews": pending.count(),
        "average_rating": average_rating,
        "low_rated_products": low_rated_products,
    }


def get_inventory_analytics(limit=20):
    stocks = InventoryStock.objects.select_related(
        "variant",
        "variant__product",
        "variant__product__category",
    ).order_by("variant__product__name", "variant__sku")

    low_stock_items = []
    out_of_stock_items = []

    for stock in stocks:
        if getattr(stock, "is_low_stock", False):
            low_stock_items.append(stock)

        if getattr(stock, "is_out_of_stock", False):
            out_of_stock_items.append(stock)

    return {
        "low_stock_count": len(low_stock_items),
        "out_of_stock_count": len(out_of_stock_items),
        "low_stock_items": low_stock_items[:limit],
        "out_of_stock_items": out_of_stock_items[:limit],
    }


def get_recent_orders(limit=10):
    return (
        Order.objects.select_related("user")
        .order_by("-created_at")[:limit]
    )


def get_recent_payment_transactions(limit=10):
    return (
        PaymentTransaction.objects.select_related(
            "intent",
            "order",
        )
        .order_by("-created_at")[:limit]
    )