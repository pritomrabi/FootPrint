from django.urls import path

from . import api_views

app_name = "orders_api"

urlpatterns = [
    # Public/customer APIs
    path("checkout/", api_views.CheckoutAPIView.as_view(), name="checkout"),
    path("my/", api_views.MyOrderListAPIView.as_view(), name="my_orders"),

    path("choices/", api_views.OrderStatusChoicesAPIView.as_view(), name="choices"),

    path("<str:order_number>/", api_views.OrderDetailAPIView.as_view(), name="order_detail"),
    path("<str:order_number>/cancel/", api_views.OrderCancelAPIView.as_view(), name="order_cancel"),

    # Staff APIs
    path("staff/orders/", api_views.StaffOrderListAPIView.as_view(), name="staff_order_list"),
    path(
        "staff/orders/<str:order_number>/",
        api_views.StaffOrderDetailAPIView.as_view(),
        name="staff_order_detail",
    ),
    path(
        "staff/orders/<str:order_number>/status/",
        api_views.StaffOrderStatusUpdateAPIView.as_view(),
        name="staff_order_status_update",
    ),
]