from rest_framework import serializers

from .models import AuditLog, FeatureFlag, SiteSetting


class SiteSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSetting
        fields = [
            "id",
            "store_name",
            "store_tagline",
            "currency_code",
            "currency_symbol",
            "support_email",
            "support_phone",
            "whatsapp_number",
            "default_delivery_fee",
            "free_delivery_enabled",
            "minimum_order_amount",
            "maintenance_mode",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class PublicSiteSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSetting
        fields = [
            "store_name",
            "store_tagline",
            "currency_code",
            "currency_symbol",
            "support_email",
            "support_phone",
            "whatsapp_number",
            "default_delivery_fee",
            "free_delivery_enabled",
            "minimum_order_amount",
            "maintenance_mode",
        ]


class FeatureFlagSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeatureFlag
        fields = [
            "id",
            "key",
            "name",
            "description",
            "is_enabled",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class PublicFeatureFlagSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeatureFlag
        fields = [
            "key",
            "name",
            "description",
            "is_enabled",
        ]


class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_display_name = serializers.CharField(source="user.display_name", read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "user",
            "user_email",
            "user_display_name",
            "action",
            "model_name",
            "object_id",
            "message",
            "ip_address",
            "metadata",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "user",
            "user_email",
            "user_display_name",
            "created_at",
        ]


class HealthCheckSerializer(serializers.Serializer):
    status = serializers.CharField()
    store_name = serializers.CharField()
    maintenance_mode = serializers.BooleanField()
    checked_at = serializers.DateTimeField()


class CoreBootstrapSerializer(serializers.Serializer):
    site_setting = PublicSiteSettingSerializer()
    feature_flags = PublicFeatureFlagSerializer(many=True)