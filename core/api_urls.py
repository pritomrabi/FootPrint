from django.urls import path

from . import api_views

app_name = "core_api"

urlpatterns = [
    # Public APIs
    path("health/", api_views.HealthCheckAPIView.as_view(), name="health"),
    path("settings/", api_views.PublicSiteSettingAPIView.as_view(), name="settings"),
    path("feature-flags/", api_views.PublicFeatureFlagListAPIView.as_view(), name="feature_flags"),
    path("bootstrap/", api_views.CoreBootstrapAPIView.as_view(), name="bootstrap"),

    # Admin APIs
    path("admin/settings/", api_views.SiteSettingAdminListAPIView.as_view(), name="admin_settings"),
    path("admin/settings/<int:pk>/", api_views.SiteSettingAdminDetailAPIView.as_view(), name="admin_setting_detail"),

    path("admin/feature-flags/", api_views.FeatureFlagAdminListAPIView.as_view(), name="admin_feature_flags"),
    path("admin/feature-flags/<slug:key>/", api_views.FeatureFlagAdminDetailAPIView.as_view(), name="admin_feature_flag_detail"),

    path("admin/audit-logs/", api_views.AuditLogAdminListAPIView.as_view(), name="admin_audit_logs"),
]