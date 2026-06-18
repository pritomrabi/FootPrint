from django.utils import timezone

from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AuditLog, FeatureFlag, SiteSetting
from .serializers import (
    AuditLogSerializer,
    FeatureFlagSerializer,
    HealthCheckSerializer,
    PublicFeatureFlagSerializer,
    PublicSiteSettingSerializer,
    SiteSettingSerializer,
)
from .utils import get_site_setting, seed_default_feature_flags


class HealthCheckAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        site_setting = get_site_setting()

        data = {
            "status": "ok",
            "store_name": site_setting.store_name,
            "maintenance_mode": site_setting.maintenance_mode,
            "checked_at": timezone.now(),
        }

        serializer = HealthCheckSerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)


class PublicSiteSettingAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        site_setting = get_site_setting()

        serializer = PublicSiteSettingSerializer(
            site_setting,
            context={"request": request},
        )

        return Response(serializer.data, status=status.HTTP_200_OK)


class PublicFeatureFlagListAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        seed_default_feature_flags()

        feature_flags = FeatureFlag.objects.all().order_by("key")

        serializer = PublicFeatureFlagSerializer(
            feature_flags,
            many=True,
            context={"request": request},
        )

        return Response(serializer.data, status=status.HTTP_200_OK)


class CoreBootstrapAPIView(APIView):
    """
    Frontend er jonno useful combined endpoint.

    Eta ekta call e site setting + feature flags return korbe.
    Next.js frontend e load komanor jonno eta best.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        site_setting = get_site_setting()
        seed_default_feature_flags()

        feature_flags = FeatureFlag.objects.all().order_by("key")

        data = {
            "site_setting": PublicSiteSettingSerializer(
                site_setting,
                context={"request": request},
            ).data,
            "feature_flags": PublicFeatureFlagSerializer(
                feature_flags,
                many=True,
                context={"request": request},
            ).data,
        }

        return Response(data, status=status.HTTP_200_OK)


class SiteSettingAdminListAPIView(ListAPIView):
    serializer_class = SiteSettingSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return SiteSetting.objects.all().order_by("-is_active", "-updated_at")


class SiteSettingAdminDetailAPIView(RetrieveAPIView):
    serializer_class = SiteSettingSerializer
    permission_classes = [IsAdminUser]
    lookup_field = "pk"

    def get_queryset(self):
        return SiteSetting.objects.all()


class FeatureFlagAdminListAPIView(ListAPIView):
    serializer_class = FeatureFlagSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        seed_default_feature_flags()
        return FeatureFlag.objects.all().order_by("key")


class FeatureFlagAdminDetailAPIView(RetrieveAPIView):
    serializer_class = FeatureFlagSerializer
    permission_classes = [IsAdminUser]
    lookup_field = "key"

    def get_queryset(self):
        seed_default_feature_flags()
        return FeatureFlag.objects.all()


class AuditLogAdminListAPIView(ListAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminUser]

    search_fields = ["action", "model_name", "object_id", "message", "user__email"]
    ordering_fields = ["created_at", "action", "model_name"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return (
            AuditLog.objects.select_related("user")
            .all()
            .order_by("-created_at")
        )