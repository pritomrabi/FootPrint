from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("", views.payment_overview_view, name="overview"),
    path("<str:intent_number>/", views.payment_detail_view, name="detail"),
    path(
        "<str:intent_number>/manual-update/",
        views.manual_payment_update_view,
        name="manual_update",
    ),
    path(
        "order/<str:order_number>/cod-paid/",
        views.mark_order_cod_paid_view,
        name="mark_order_cod_paid",
    ),
    path(
        "order/<str:order_number>/create-intent/",
        views.create_intent_for_order_view,
        name="create_intent_for_order",
    ),
]