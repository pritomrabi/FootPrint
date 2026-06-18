from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("checkout/", views.checkout_view, name="checkout"),
    path("my/", views.my_orders_view, name="my_orders"),

    path("manage/", views.staff_order_list_view, name="staff_order_list"),
    path(
        "manage/<str:order_number>/status/",
        views.staff_order_status_update_view,
        name="staff_order_status_update",
    ),

    path("success/<str:order_number>/", views.order_success_view, name="order_success"),

    # dynamic URL always last
    path("<str:order_number>/", views.order_detail_view, name="order_detail"),
]