from django.urls import path

from . import api_views

app_name = "policy_api"

urlpatterns = [
    path("bootstrap/", api_views.PolicyBootstrapAPIView.as_view(), name="bootstrap"),
    path("links/", api_views.PolicyLinkListAPIView.as_view(), name="links"),
    path("pages/", api_views.PolicyPageListAPIView.as_view(), name="pages"),
    path("pages/<slug:slug>/", api_views.PolicyPageDetailAPIView.as_view(), name="page_detail"),

    path("admin/pages/", api_views.PolicyPageAdminListAPIView.as_view(), name="admin_pages"),
]