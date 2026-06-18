from django.urls import path

from . import views

app_name = "marketing"

urlpatterns = [
    path("", views.marketing_preview_view, name="preview"),
    path("banner/<int:pk>/", views.banner_detail_view, name="banner_detail"),
]