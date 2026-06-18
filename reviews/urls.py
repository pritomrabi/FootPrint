from django.urls import path

from . import views

app_name = "reviews"

urlpatterns = [
    path("my/", views.my_reviews_view, name="my_reviews"),

    path(
        "product/<slug:slug>/",
        views.product_review_form_view,
        name="product_review_form",
    ),
    path(
        "product/<slug:slug>/submit/",
        views.submit_product_review_view,
        name="submit_product_review",
    ),

    path(
        "order-item/<int:order_item_id>/",
        views.order_item_review_form_view,
        name="order_item_review_form",
    ),
    path(
        "order-item/<int:order_item_id>/submit/",
        views.submit_order_item_review_view,
        name="submit_order_item_review",
    ),
]