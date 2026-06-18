from django.urls import path

from . import api_views

app_name = "marketing_api"

urlpatterns = [
    # Public APIs
    path("announcements/", api_views.AnnouncementBarListAPIView.as_view(), name="announcements"),

    path("banners/", api_views.MarketingBannerListAPIView.as_view(), name="banners"),
    path("banners/<int:pk>/", api_views.MarketingBannerDetailAPIView.as_view(), name="banner_detail"),

    path("banners/homepage-hero/", api_views.HomepageHeroBannerListAPIView.as_view(), name="homepage_hero_banners"),
    path("banners/shop-top/", api_views.ShopTopBannerListAPIView.as_view(), name="shop_top_banners"),
    path("banners/product-detail/", api_views.ProductDetailBannerListAPIView.as_view(), name="product_detail_banners"),

    path("promo-sections/", api_views.PromoSectionListAPIView.as_view(), name="promo_sections"),
    path("campaign-blocks/", api_views.CampaignBlockListAPIView.as_view(), name="campaign_blocks"),

    path("bootstrap/", api_views.MarketingBootstrapAPIView.as_view(), name="marketing_bootstrap"),

    # Admin APIs
    path("admin/ad-placements/", api_views.AdPlacementAdminListAPIView.as_view(), name="admin_ad_placements"),
    path("admin/banners/", api_views.MarketingBannerAdminListAPIView.as_view(), name="admin_banners"),
    path("admin/promo-sections/", api_views.PromoSectionAdminListAPIView.as_view(), name="admin_promo_sections"),
    path("admin/campaign-blocks/", api_views.CampaignBlockAdminListAPIView.as_view(), name="admin_campaign_blocks"),
]