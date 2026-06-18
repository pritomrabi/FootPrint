from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path("_nested_admin/", include("nested_admin.urls")),
    path("admin/", admin.site.urls),
    # basic pages
    path(
        "",
        TemplateView.as_view(template_name="home.html"),
        name="home",
    ),
    # accounts
    path("accounts/", include("accounts.urls")),

    # # allauth social login urls
    # path("auth/", include("allauth.urls")),

    # # ecommerce apps - urls files will be created later
    path("core/", include("core.urls")),
    path("shop/", include("catalog.urls")),
    path("marketing/", include("marketing.urls")),
    path("inventory/", include("inventory.urls")),
    path("pricing/", include("pricing.urls")),
    path("cart/", include("cart.urls")),
    path("orders/", include("orders.urls")),
    path("payments/", include("payments.urls")),
    path("shipping/", include("shipping.urls")),
    path("wishlist/", include("wishlist.urls")),
    path("notifications/", include("notifications.urls")),
    path("reviews/", include("reviews.urls")),
    path("analytics/", include("analytics.urls")),

     # API routes
    path("api/accounts/", include("accounts.api_urls")),
    path("api/core/", include("core.api_urls")),
    path("api/shop/", include("catalog.api_urls")),
    path("api/marketing/", include("marketing.api_urls")),
    # path("api/inventory/", include("inventory.api_urls")),
    path("api/pricing/", include("pricing.api_urls")),
    path("api/cart/", include("cart.api_urls")),
    path("api/orders/", include("orders.api_urls")),
    # path("api/payments/", include("payments.api_urls")),
    # path("api/shipping/", include("shipping.api_urls")),
    path("api/wishlist/", include("wishlist.api_urls")),
    path("api/notifications/", include("notifications.api_urls")),
    path("api/reviews/", include("reviews.api_urls")),
    # path("api/analytics/", include("analytics.api_urls")),
    path("api/contact/", include("contact.api_urls")),
    path("api/policies/", include("policy.api_urls")),

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)