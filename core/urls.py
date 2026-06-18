from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("health/", views.health_check_view, name="health"),
    path("settings/", views.settings_overview_view, name="settings_overview"),
]