from django.urls import path

from . import views

app_name = "inventory"

urlpatterns = [
    path("", views.stock_list_view, name="stock_list"),
    path("stock/<int:pk>/", views.stock_detail_view, name="stock_detail"),
    path("stock/<int:pk>/adjust/", views.stock_adjust_view, name="stock_adjust"),
]