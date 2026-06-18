from django.db.models import Prefetch, Q
from django.utils import timezone

from .models import AnnouncementBar, CampaignBlock, MarketingBanner, PromoSection


def live_start_filter(now):
    return Q(starts_at__isnull=True) | Q(starts_at__lte=now)


def live_end_filter(now):
    return Q(ends_at__isnull=True) | Q(ends_at__gte=now)


def get_active_announcements():
    now = timezone.now()

    return (
        AnnouncementBar.objects.filter(is_active=True)
        .filter(live_start_filter(now), live_end_filter(now))
        .order_by("sort_order", "-created_at")
    )


def get_banners_by_placement(placement, limit=None):
    now = timezone.now()

    queryset = (
        MarketingBanner.objects.filter(
            is_active=True,
            placement=placement,
        )
        .filter(live_start_filter(now), live_end_filter(now))
        .select_related(
            "product",
            "category",
            "collection",
        )
        .order_by("sort_order", "-created_at")
    )

    if limit:
        return queryset[:limit]

    return queryset


def get_homepage_hero_banners():
    return get_banners_by_placement(
        MarketingBanner.Placement.HOMEPAGE_HERO,
        limit=5,
    )


def get_shop_top_banners():
    return get_banners_by_placement(
        MarketingBanner.Placement.SHOP_TOP,
        limit=3,
    )


def get_product_detail_banners(product=None):
    banners = get_banners_by_placement(
        MarketingBanner.Placement.PRODUCT_DETAIL,
        limit=None,
    )

    if product is None:
        return banners[:3]

    product_specific_ids = list(
        banners.filter(product=product).values_list("id", flat=True)
    )
    generic_ids = list(
        banners.filter(product__isnull=True).values_list("id", flat=True)
    )

    banner_ids = product_specific_ids + generic_ids

    return banners.filter(id__in=banner_ids).order_by("sort_order", "-created_at")[:3]


def get_active_promo_sections(placement=None):
    now = timezone.now()

    queryset = (
        PromoSection.objects.filter(is_active=True)
        .filter(live_start_filter(now), live_end_filter(now))
        .prefetch_related(
            Prefetch("products"),
            Prefetch("categories"),
        )
        .order_by("sort_order", "-created_at")
    )

    if placement:
        queryset = queryset.filter(placement=placement)

    return queryset


def get_active_campaign_blocks():
    now = timezone.now()

    return (
        CampaignBlock.objects.filter(is_active=True)
        .filter(live_start_filter(now), live_end_filter(now))
        .order_by("sort_order", "-created_at")
    )


def get_marketing_context():
    return {
        "announcements": get_active_announcements(),
        "homepage_hero_banners": get_homepage_hero_banners(),
        "shop_top_banners": get_shop_top_banners(),
        "homepage_promo_sections": get_active_promo_sections(
            placement=PromoSection.Placement.HOMEPAGE,
        ),
        "shop_promo_sections": get_active_promo_sections(
            placement=PromoSection.Placement.SHOP,
        ),
        "campaign_blocks": get_active_campaign_blocks(),
    }