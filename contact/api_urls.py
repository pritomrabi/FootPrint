from django.urls import path

from . import api_views

app_name = "contact_api"

urlpatterns = [
    path("bootstrap/", api_views.ContactBootstrapAPIView.as_view(), name="bootstrap"),
    path("profile/", api_views.ContactProfileAPIView.as_view(), name="profile"),
    path("faqs/", api_views.ContactFAQListAPIView.as_view(), name="faqs"),
    path("messages/", api_views.ContactMessageCreateAPIView.as_view(), name="message_create"),

    path(
        "admin/messages/",
        api_views.ContactMessageAdminListAPIView.as_view(),
        name="admin_messages",
    ),
]