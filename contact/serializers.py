from rest_framework import serializers

from .models import ContactFAQ, ContactMessage, ContactProfile


class ContactProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactProfile
        fields = [
            "id",
            "name",
            "tagline",
            "email",
            "phone",
            "whatsapp",
            "address",
            "city",
            "country",
            "map_url",
            "facebook_url",
            "instagram_url",
            "linkedin_url",
            "support_hours",
        ]


class ContactFAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactFAQ
        fields = [
            "id",
            "question",
            "answer",
            "sort_order",
        ]


class ContactMessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = [
            "full_name",
            "email",
            "phone",
            "inquiry_type",
            "subject",
            "message",
        ]

    def validate_full_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError("Full name is too short.")

        return value

    def validate_subject(self, value):
        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError("Subject is too short.")

        return value

    def validate_message(self, value):
        value = value.strip()

        if len(value) < 10:
            raise serializers.ValidationError("Message should be at least 10 characters.")

        return value


class ContactMessageSerializer(serializers.ModelSerializer):
    inquiry_type_display = serializers.CharField(
        source="get_inquiry_type_display",
        read_only=True,
    )
    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    class Meta:
        model = ContactMessage
        fields = [
            "id",
            "full_name",
            "email",
            "phone",
            "inquiry_type",
            "inquiry_type_display",
            "subject",
            "message",
            "status",
            "status_display",
            "admin_note",
            "created_at",
            "updated_at",
            "replied_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "admin_note",
            "created_at",
            "updated_at",
            "replied_at",
        ]