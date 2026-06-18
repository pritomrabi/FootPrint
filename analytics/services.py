from datetime import datetime

from django.utils import timezone

from .selectors import (
    get_best_selling_products,
    get_best_selling_variants,
    get_campaign_discount_summary,
    get_cart_summary,
    get_category_sales_summary,
    get_coupon_summary,
    get_date_range,
    get_inventory_analytics,
    get_order_status_summary,
    get_payment_intent_summary,
    get_payment_status_summary,
    get_recent_orders,
    get_recent_payment_transactions,
    get_review_analytics,
    get_sales_summary,
)


def parse_date(value):
    if not value:
        return None

    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
        return timezone.make_aware(parsed)
    except ValueError:
        return None


def get_dashboard_filters(request):
    period = request.GET.get("period", "30d")
    start_date = parse_date(request.GET.get("start_date"))
    end_date = parse_date(request.GET.get("end_date"))

    if end_date:
        end_date = end_date.replace(hour=23, minute=59, second=59)

    start_date, end_date = get_date_range(
        period=period,
        start_date=start_date,
        end_date=end_date,
    )

    return {
        "period": period,
        "start_date": start_date,
        "end_date": end_date,
    }


def get_analytics_dashboard_context(request):
    filters = get_dashboard_filters(request)

    start_date = filters["start_date"]
    end_date = filters["end_date"]

    return {
        "page_title": "Analytics Dashboard",
        "filters": filters,

        "sales_summary": get_sales_summary(start_date, end_date),
        "order_status_summary": get_order_status_summary(start_date, end_date),
        "payment_status_summary": get_payment_status_summary(start_date, end_date),
        "payment_intent_summary": get_payment_intent_summary(start_date, end_date),

        "best_selling_products": get_best_selling_products(start_date, end_date),
        "best_selling_variants": get_best_selling_variants(start_date, end_date),
        "category_sales_summary": get_category_sales_summary(start_date, end_date),

        "coupon_summary": get_coupon_summary(start_date, end_date),
        "campaign_discount_summary": get_campaign_discount_summary(start_date, end_date),

        "cart_summary": get_cart_summary(),
        "review_analytics": get_review_analytics(),
        "inventory_analytics": get_inventory_analytics(),

        "recent_orders": get_recent_orders(),
        "recent_payment_transactions": get_recent_payment_transactions(),
    }