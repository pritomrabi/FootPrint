from rest_framework import serializers

from .models import (
    NotificationChannel,
    NotificationLog,
    NotificationPreference,
    NotificationStatus,
    NotificationTemplate,
)


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = [
            "id",
            "key",
            "name",
            "channel",
            "subject",
            "body",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class NotificationLogSerializer(serializers.ModelSerializer):
    template_key = serializers.CharField(source="template.key", read_only=True)
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    payment_intent_number = serializers.CharField(
        source="payment_intent.intent_number",
        read_only=True,
    )
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = NotificationLog
        fields = [
            "id",
            "template",
            "template_key",
            "key",
            "channel",
            "recipient",
            "subject",
            "message",
            "status",
            "error_message",
            "order",
            "order_number",
            "payment_intent",
            "payment_intent_number",
            "user",
            "user_email",
            "metadata",
            "created_at",
            "sent_at",
        ]
        read_only_fields = [
            "id",
            "template_key",
            "order_number",
            "payment_intent_number",
            "user_email",
            "created_at",
            "sent_at",
        ]


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = [
            "email_enabled",
            "sms_enabled",
            "whatsapp_enabled",
            "order_updates_enabled",
            "payment_updates_enabled",
            "marketing_enabled",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]


class NotificationChoiceSerializer(serializers.Serializer):
    channels = serializers.ListField()
    statuses = serializers.ListField()