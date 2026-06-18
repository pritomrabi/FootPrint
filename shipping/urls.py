from django.urls import path

from . import views

app_name = "shipping"

urlpatterns = [
    path("", views.shipment_list_view, name="shipment_list"),
    path("create/<str:order_number>/", views.shipment_create_view, name="shipment_create"),
    path("track/<str:shipment_number>/", views.shipment_tracking_public_view, name="public_tracking"),
    path("<str:shipment_number>/", views.shipment_detail_view, name="shipment_detail"),
    path("<str:shipment_number>/update/", views.shipment_update_view, name="shipment_update"),
]