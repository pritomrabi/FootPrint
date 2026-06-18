from django.urls import path

from . import views

app_name = "cart"

urlpatterns = [
    path("", views.cart_detail_view, name="cart_detail"),
    path("add/<int:variant_id>/", views.add_to_cart_view, name="add_to_cart"),
    path("update/<int:variant_id>/", views.update_cart_view, name="update_cart"),
    path("remove/<int:variant_id>/", views.remove_from_cart_view, name="remove_from_cart"),
    path("clear/", views.clear_cart_view, name="clear_cart"),
    path("apply-coupon/", views.apply_coupon_view, name="apply_coupon"),
    path("remove-coupon/", views.remove_coupon_view, name="remove_coupon"),
]