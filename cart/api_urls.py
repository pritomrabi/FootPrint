from django.urls import path

from . import api_views

app_name = "cart_api"

urlpatterns = [
    path("", api_views.CartDetailAPIView.as_view(), name="cart_detail"),

    path("add/", api_views.CartAddAPIView.as_view(), name="add_to_cart"),
    path("update/<int:variant_id>/", api_views.CartUpdateAPIView.as_view(), name="update_cart"),
    path("remove/<int:variant_id>/", api_views.CartRemoveAPIView.as_view(), name="remove_from_cart"),

    path("clear/", api_views.CartClearAPIView.as_view(), name="clear_cart"),

    path("apply-coupon/", api_views.CartApplyCouponAPIView.as_view(), name="apply_coupon"),
    path("remove-coupon/", api_views.CartRemoveCouponAPIView.as_view(), name="remove_coupon"),
]