from django.urls import path

from . import api_views

app_name = "pricing_api"

urlpatterns = [
    # Frontend public APIs
    path("quote/", api_views.CartQuoteAPIView.as_view(), name="quote"),
    path("coupons/validate/", api_views.CouponValidateAPIView.as_view(), name="coupon_validate"),
    path("coupons/", api_views.ActiveCouponListAPIView.as_view(), name="active_coupons"),
    path("campaigns/", api_views.ActiveCampaignListAPIView.as_view(), name="active_campaigns"),
    path("bootstrap/", api_views.PricingBootstrapAPIView.as_view(), name="pricing_bootstrap"),

    # Admin APIs
    path("admin/coupons/", api_views.CouponAdminListAPIView.as_view(), name="admin_coupons"),
    path("admin/campaigns/", api_views.CampaignAdminListAPIView.as_view(), name="admin_campaigns"),
    path(
        "admin/coupon-redemptions/",
        api_views.CouponRedemptionAdminListAPIView.as_view(),
        name="admin_coupon_redemptions",
    ),
]