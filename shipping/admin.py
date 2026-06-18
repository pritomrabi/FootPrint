from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import CourierProvider, DeliveryZone, Shipment, ShipmentTimeline


class ShipmentTimelineInline(admin.TabularInline):
    model = ShipmentTimeline
    extra = 0
    can_delete = False
    readonly_fields = (
        "status",
        "title",
        "message",
        "location",
        "raw_payload",
        "created_by",
        "created_at",
    )


@admin.register(DeliveryZone)
class DeliveryZoneAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "division",
        "city",
        "area",
        "base_fee",
        "estimated_days_min",
        "estimated_days_max",
        "is_active",
        "sort_order",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "division",
        "city",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "name",
        "division",
        "city",
        "area",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_editable = (
        "base_fee",
        "is_active",
        "sort_order",
    )


@admin.register(CourierProvider)
class CourierProviderAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "phone",
        "is_active",
        "supports_api",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "supports_api",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "name",
        "code",
        "phone",
        "website_url",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    prepopulated_fields = {
        "code": ("name",),
    }
    list_editable = (
        "is_active",
        "supports_api",
    )


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = (
        "shipment_number",
        "order_link",
        "courier",
        "status",
        "tracking_code",
        "shipping_cost",
        "shipped_at",
        "delivered_at",
        "created_at",
    )
    list_filter = (
        "status",
        "courier",
        "created_at",
        "shipped_at",
        "delivered_at",
    )
    search_fields = (
        "shipment_number",
        "order__order_number",
        "order__customer_name",
        "order__customer_phone",
        "tracking_code",
        "tracking_url",
        "note",
    )
    readonly_fields = (
        "shipment_number",
        "order",
        "tracking_url",
        "created_by",
        "created_at",
        "updated_at",
        "shipped_at",
        "delivered_at",
    )
    inlines = [
        ShipmentTimelineInline,
    ]
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Shipment",
            {
                "fields": (
                    "shipment_number",
                    "order",
                    "status",
                    "courier",
                    "tracking_code",
                    "tracking_url",
                )
            },
        ),
        (
            "Cost / Delivery",
            {
                "fields": (
                    "shipping_cost",
                    "expected_delivery_date",
                    "shipped_at",
                    "delivered_at",
                )
            },
        ),
        (
            "Notes",
            {
                "fields": (
                    "note",
                )
            },
        ),
        (
            "Audit",
            {
                "fields": (
                    "created_by",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    def order_link(self, obj):
        url = reverse("admin:orders_order_change", args=[obj.order_id])
        return format_html('<a href="{}">{}</a>', url, obj.order.order_number)

    order_link.short_description = "Order"


@admin.register(ShipmentTimeline)
class ShipmentTimelineAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "shipment",
        "status",
        "title",
        "location",
        "created_by",
    )
    list_filter = (
        "status",
        "created_at",
    )
    search_fields = (
        "shipment__shipment_number",
        "shipment__order__order_number",
        "title",
        "message",
        "location",
    )
    readonly_fields = (
        "shipment",
        "status",
        "title",
        "message",
        "location",
        "raw_payload",
        "created_by",
        "created_at",
    )
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser