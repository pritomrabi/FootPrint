from django.db.models import Count, Sum
from django.utils import timezone

from .models import Campaign, Coupon, CouponRedemption
from .services import live_end_filter, live_start_filter


def get_active_coupons():
    now = timezone.now()

    return (
        Coupon.objects.filter(is_active=True)
        .filter(live_start_filter(now), live_end_filter(now))
        .prefetch_related(
            "products",
            "categories",
            "collections",
        )
        .order_by("code")
    )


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


def get_coupon_by_code(code):
    if not code:
        return None

    return Coupon.objects.filter(code=code.strip().upper()).first()


def get_pricing_dashboard_context():
    active_coupons = get_active_coupons()
    active_campaigns = get_active_campaigns()

    redemption_summary = CouponRedemption.objects.aggregate(
        total_redemptions=Count("id"),
        total_discount=Sum("discount_amount"),
    )

    return {
        "active_coupons": active_coupons,
        "active_campaigns": active_campaigns,
        "total_redemptions": redemption_summary.get("total_redemptions") or 0,
        "total_coupon_discount": redemption_summary.get("total_discount") or 0,
    }