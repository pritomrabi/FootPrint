from django.contrib import admin
from django.utils import timezone

from .models import ContactFAQ, ContactMessage, ContactProfile


@admin.register(ContactProfile)
class ContactProfileAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "phone",
        "whatsapp",
        "city",
        "is_active",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "country",
        "city",
    )
    search_fields = (
        "name",
        "email",
        "phone",
        "whatsapp",
        "address",
        "city",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(ContactFAQ)
class ContactFAQAdmin(admin.ModelAdmin):
    list_display = (
        "question",
        "sort_order",
        "is_active",
        "updated_at",
    )
    list_editable = (
        "sort_order",
        "is_active",
    )
    list_filter = (
        "is_active",
        "created_at",
    )
    search_fields = (
        "question",
        "answer",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email",
        "phone",
        "inquiry_type",
        "subject",
        "status",
        "created_at",
    )
    list_filter = (
        "status",
        "inquiry_type",
        "created_at",
    )
    search_fields = (
        "full_name",
        "email",
        "phone",
        "subject",
        "message",
    )
    readonly_fields = (
        "full_name",
        "email",
        "phone",
        "inquiry_type",
        "subject",
        "message",
        "user",
        "ip_address",
        "user_agent",
        "created_at",
        "updated_at",
    )
    actions = [
        "mark_in_progress",
        "mark_replied",
        "mark_closed",
        "mark_spam",
    ]

    fieldsets = (
        (
            "Message",
            {
                "fields": (
                    "full_name",
                    "email",
                    "phone",
                    "inquiry_type",
                    "subject",
                    "message",
                )
            },
        ),
        (
            "Status",
            {
                "fields": (
                    "status",
                    "admin_note",
                    "replied_at",
                )
            },
        ),
        (
            "Tracking",
            {
                "fields": (
                    "user",
                    "ip_address",
                    "user_agent",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    def mark_in_progress(self, request, queryset):
        queryset.update(status=ContactMessage.Status.IN_PROGRESS)

    def mark_replied(self, request, queryset):
        queryset.update(
            status=ContactMessage.Status.REPLIED,
            replied_at=timezone.now(),
        )

    def mark_closed(self, request, queryset):
        queryset.update(status=ContactMessage.Status.CLOSED)

    def mark_spam(self, request, queryset):
        queryset.update(status=ContactMessage.Status.SPAM)

    mark_in_progress.short_description = "Mark selected messages as in progress"
    mark_replied.short_description = "Mark selected messages as replied"
    mark_closed.short_description = "Mark selected messages as closed"
    mark_spam.short_description = "Mark selected messages as spam"