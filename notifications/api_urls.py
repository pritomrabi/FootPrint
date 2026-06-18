from django.urls import path

from . import api_views

app_name = "notifications_api"

urlpatterns = [
    # User
    path(
        "preferences/me/",
        api_views.MyNotificationPreferenceAPIView.as_view(),
        name="my_notification_preference",
    ),

    # Admin
    path("admin/overview/", api_views.NotificationOverviewAPIView.as_view(), name="admin_overview"),

    path("admin/logs/", api_views.NotificationLogListAPIView.as_view(), name="admin_logs"),
    path("admin/logs/failed/", api_views.FailedNotificationLogListAPIView.as_view(), name="admin_failed_logs"),
    path("admin/logs/<int:pk>/", api_views.NotificationLogDetailAPIView.as_view(), name="admin_log_detail"),

    path(
        "admin/templates/",
        api_views.NotificationTemplateListAPIView.as_view(),
        name="admin_templates",
    ),
    path(
        "admin/templates/<int:pk>/",
        api_views.NotificationTemplateDetailAPIView.as_view(),
        name="admin_template_detail",
    ),

    path("admin/choices/", api_views.NotificationChoiceAPIView.as_view(), name="admin_choices"),
]