from django.urls import path

from . import views

app_name = "wishlist"

urlpatterns = [
    path("", views.wishlist_detail_view, name="wishlist_detail"),

    path("add/<int:product_id>/", views.add_to_wishlist_view, name="add_to_wishlist"),
    path(
        "add/<int:product_id>/<int:variant_id>/",
        views.add_to_wishlist_view,
        name="add_to_wishlist_variant",
    ),

    path(
        "remove/<int:product_id>/",
        views.remove_from_wishlist_view,
        name="remove_from_wishlist",
    ),
    path(
        "remove/<int:product_id>/<int:variant_id>/",
        views.remove_from_wishlist_view,
        name="remove_from_wishlist_variant",
    ),

    path(
        "toggle/<int:product_id>/",
        views.toggle_wishlist_view,
        name="toggle_wishlist",
    ),
    path(
        "toggle/<int:product_id>/<int:variant_id>/",
        views.toggle_wishlist_view,
        name="toggle_wishlist_variant",
    ),

    path("clear/", views.clear_wishlist_view, name="clear_wishlist"),
]