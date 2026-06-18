from django.contrib import admin

from .models import AuditLog, FeatureFlag, SiteSetting


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = (
        "store_name",
        "currency_code",
        "currency_symbol",
        "default_delivery_fee",
        "free_delivery_enabled",
        "maintenance_mode",
        "is_active",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "maintenance_mode",
        "free_delivery_enabled",
        "currency_code",
    )
    search_fields = (
        "store_name",
        "store_tagline",
        "support_email",
        "support_phone",
        "whatsapp_number",
    )
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            "Store Identity",
            {
                "fields": (
                    "store_name",
                    "store_tagline",
                    "is_active",
                    "maintenance_mode",
                )
            },
        ),
        (
            "Currency",
            {
                "fields": (
                    "currency_code",
                    "currency_symbol",
                )
            },
        ),
        (
            "Support Contact",
            {
                "fields": (
                    "support_email",
                    "support_phone",
                    "whatsapp_number",
                )
            },
        ),
        (
            "Delivery / Order Defaults",
            {
                "fields": (
                    "default_delivery_fee",
                    "free_delivery_enabled",
                    "minimum_order_amount",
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


@admin.register(FeatureFlag)
class FeatureFlagAdmin(admin.ModelAdmin):
    list_display = (
        "key",
        "name",
        "is_enabled",
        "updated_at",
    )
    list_filter = (
        "is_enabled",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "key",
        "name",
        "description",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Flag Details",
            {
                "fields": (
                    "key",
                    "name",
                    "description",
                    "is_enabled",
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


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "action",
        "user",
        "model_name",
        "object_id",
        "ip_address",
    )
    list_filter = (
        "action",
        "model_name",
        "created_at",
    )
    search_fields = (
        "action",
        "message",
        "model_name",
        "object_id",
        "user__email",
        "user__username",
    )
    readonly_fields = (
        "user",
        "action",
        "model_name",
        "object_id",
        "message",
        "ip_address",
        "metadata",
        "created_at",
    )

    fieldsets = (
        (
            "Audit Info",
            {
                "fields": (
                    "created_at",
                    "user",
                    "action",
                    "message",
                )
            },
        ),
        (
            "Related Object",
            {
                "fields": (
                    "model_name",
                    "object_id",
                )
            },
        ),
        (
            "Request Info",
            {
                "fields": (
                    "ip_address",
                    "metadata",
                )
            },
        ),
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser