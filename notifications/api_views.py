from django.db.models import Q

from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    NotificationChannel,
    NotificationLog,
    NotificationPreference,
    NotificationStatus,
    NotificationTemplate,
)
from .selectors import (
    get_failed_notification_logs,
    get_logs_by_status,
    get_recent_notification_logs,
)
from .serializers import (
    NotificationLogSerializer,
    NotificationPreferenceSerializer,
    NotificationTemplateSerializer,
)


class MyNotificationPreferenceAPIView(RetrieveUpdateAPIView):
    """
    Logged-in user notification preference.

    GET/PATCH /api/notifications/preferences/me/
    """

    serializer_class = NotificationPreferenceSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        preference, _ = NotificationPreference.objects.get_or_create(
            user=self.request.user,
        )
        return preference


class NotificationOverviewAPIView(APIView):
    """
    Admin overview: recent logs + failed logs.
    """

    permission_classes = [IsAdminUser]

    def get(self, request):
        recent_logs = get_recent_notification_logs(limit=50)
        failed_logs = get_failed_notification_logs(limit=30)

        return Response(
            {
                "recent_logs": NotificationLogSerializer(
                    recent_logs,
                    many=True,
                    context={"request": request},
                ).data,
                "failed_logs": NotificationLogSerializer(
                    failed_logs,
                    many=True,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class NotificationLogListAPIView(ListAPIView):
    serializer_class = NotificationLogSerializer
    permission_classes = [IsAdminUser]

    search_fields = [
        "key",
        "recipient",
        "subject",
        "message",
        "error_message",
        "order__order_number",
        "user__email",
    ]
    ordering_fields = ["created_at", "sent_at", "status", "channel"]
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = (
            NotificationLog.objects.select_related(
                "template",
                "order",
                "payment_intent",
                "user",
            )
            .all()
            .order_by("-created_at")
        )

        status_value = self.request.query_params.get("status", "").strip()
        channel = self.request.query_params.get("channel", "").strip()
        key = self.request.query_params.get("key", "").strip()
        search = self.request.query_params.get("search", "").strip()

        if status_value:
            queryset = queryset.filter(status=status_value)

        if channel:
            queryset = queryset.filter(channel=channel)

        if key:
            queryset = queryset.filter(key=key)

        if search:
            queryset = queryset.filter(
                Q(key__icontains=search)
                | Q(recipient__icontains=search)
                | Q(subject__icontains=search)
                | Q(message__icontains=search)
                | Q(error_message__icontains=search)
                | Q(order__order_number__icontains=search)
                | Q(user__email__icontains=search)
            )

        return queryset


class FailedNotificationLogListAPIView(ListAPIView):
    serializer_class = NotificationLogSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return get_failed_notification_logs(limit=100)


class NotificationLogDetailAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        log = (
            NotificationLog.objects.select_related(
                "template",
                "order",
                "payment_intent",
                "user",
            )
            .filter(pk=pk)
            .first()
        )

        if log is None:
            return Response(
                {
                    "success": False,
                    "message": "Notification log not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "success": True,
                "log": NotificationLogSerializer(
                    log,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class NotificationTemplateListAPIView(ListAPIView):
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAdminUser]

    search_fields = ["key", "name", "subject", "body"]
    ordering_fields = ["key", "channel", "created_at", "updated_at"]
    ordering = ["key", "channel"]

    def get_queryset(self):
        queryset = NotificationTemplate.objects.all().order_by("key", "channel")

        channel = self.request.query_params.get("channel", "").strip()
        key = self.request.query_params.get("key", "").strip()
        active = self.request.query_params.get("is_active", "").strip().lower()
        search = self.request.query_params.get("search", "").strip()

        if channel:
            queryset = queryset.filter(channel=channel)

        if key:
            queryset = queryset.filter(key=key)

        if active in ["true", "1", "yes"]:
            queryset = queryset.filter(is_active=True)

        if active in ["false", "0", "no"]:
            queryset = queryset.filter(is_active=False)

        if search:
            queryset = queryset.filter(
                Q(key__icontains=search)
                | Q(name__icontains=search)
                | Q(subject__icontains=search)
                | Q(body__icontains=search)
            )

        return queryset


class NotificationTemplateDetailAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        template = NotificationTemplate.objects.filter(pk=pk).first()

        if template is None:
            return Response(
                {
                    "success": False,
                    "message": "Notification template not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "success": True,
                "template": NotificationTemplateSerializer(
                    template,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class NotificationChoiceAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response(
            {
                "channels": [
                    {
                        "value": value,
                        "label": label,
                    }
                    for value, label in NotificationChannel.choices
                ],
                "statuses": [
                    {
                        "value": value,
                        "label": label,
                    }
                    for value, label in NotificationStatus.choices
                ],
            },
            status=status.HTTP_200_OK,
        )