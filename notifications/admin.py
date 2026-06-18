from django.contrib import admin

from .models import (
    NotificationLog,
    NotificationPreference,
    NotificationTemplate,
)


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = (
        "key",
        "name",
        "channel",
        "is_active",
        "updated_at",
    )
    list_filter = (
        "channel",
        "is_active",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "key",
        "name",
        "subject",
        "body",
    )
    list_editable = (
        "is_active",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    fieldsets = (
        (
            "Template",
            {
                "fields": (
                    "key",
                    "name",
                    "channel",
                    "subject",
                    "body",
                    "is_active",
                )
            },
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "key",
        "channel",
        "recipient",
        "status",
        "order",
        "payment_intent",
        "sent_at",
    )
    list_filter = (
        "channel",
        "status",
        "created_at",
        "sent_at",
    )
    search_fields = (
        "key",
        "recipient",
        "subject",
        "message",
        "error_message",
        "order__order_number",
        "payment_intent__intent_number",
        "user__email",
        "user__username",
    )
    readonly_fields = (
        "template",
        "key",
        "channel",
        "recipient",
        "subject",
        "message",
        "status",
        "error_message",
        "order",
        "payment_intent",
        "user",
        "metadata",
        "created_at",
        "sent_at",
    )
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "email_enabled",
        "sms_enabled",
        "whatsapp_enabled",
        "order_updates_enabled",
        "payment_updates_enabled",
        "marketing_enabled",
        "updated_at",
    )
    list_filter = (
        "email_enabled",
        "sms_enabled",
        "whatsapp_enabled",
        "order_updates_enabled",
        "payment_updates_enabled",
        "marketing_enabled",
    )
    search_fields = (
        "user__email",
        "user__username",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )