from django.contrib import admin

from .models import InventoryStock, StockMovement


class LowStockListFilter(admin.SimpleListFilter):
    title = "Stock Status"
    parameter_name = "stock_status"

    def lookups(self, request, model_admin):
        return (
            ("low", "Low Stock"),
            ("out", "Out of Stock"),
            ("healthy", "Healthy"),
            ("backorder", "Backorder Allowed"),
            ("not_tracking", "Tracking Disabled"),
        )

    def queryset(self, request, queryset):
        value = self.value()

        if value == "out":
            return queryset.filter(
                is_tracking_enabled=True,
                allow_backorder=False,
                available_quantity__lte=0,
            )

        if value == "low":
            ids = [
                stock.id
                for stock in queryset
                if stock.is_low_stock
            ]
            return queryset.filter(id__in=ids)

        if value == "healthy":
            ids = [
                stock.id
                for stock in queryset
                if not stock.is_low_stock and not stock.is_out_of_stock
            ]
            return queryset.filter(id__in=ids)

        if value == "backorder":
            return queryset.filter(allow_backorder=True)

        if value == "not_tracking":
            return queryset.filter(is_tracking_enabled=False)

        return queryset


@admin.register(InventoryStock)
class InventoryStockAdmin(admin.ModelAdmin):
    list_display = (
        "variant",
        "product_name",
        "sku",
        "available_quantity",
        "reserved_quantity",
        "total_quantity",
        "low_stock_threshold",
        "is_low_stock_display",
        "is_out_of_stock_display",
        "is_tracking_enabled",
        "allow_backorder",
        "updated_at",
    )
    list_filter = (
        LowStockListFilter,
        "is_tracking_enabled",
        "allow_backorder",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "variant__sku",
        "variant__name",
        "variant__product__name",
        "variant__product__slug",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
        "total_quantity",
        "is_low_stock_display",
        "is_out_of_stock_display",
    )
    list_editable = (
        "available_quantity",
        "reserved_quantity",
        "low_stock_threshold",
        "is_tracking_enabled",
        "allow_backorder",
    )

    fieldsets = (
        (
            "Variant",
            {
                "fields": (
                    "variant",
                )
            },
        ),
        (
            "Stock Quantity",
            {
                "fields": (
                    "available_quantity",
                    "reserved_quantity",
                    "total_quantity",
                    "low_stock_threshold",
                )
            },
        ),
        (
            "Rules",
            {
                "fields": (
                    "is_tracking_enabled",
                    "allow_backorder",
                    "is_low_stock_display",
                    "is_out_of_stock_display",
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

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            "variant",
            "variant__product",
        )

    def product_name(self, obj):
        return obj.variant.product.name

    product_name.short_description = "Product"

    def sku(self, obj):
        return obj.variant.sku

    sku.short_description = "SKU"

    def is_low_stock_display(self, obj):
        return obj.is_low_stock

    is_low_stock_display.boolean = True
    is_low_stock_display.short_description = "Low Stock"

    def is_out_of_stock_display(self, obj):
        return obj.is_out_of_stock

    is_out_of_stock_display.boolean = True
    is_out_of_stock_display.short_description = "Out of Stock"


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "variant",
        "sku",
        "movement_type",
        "quantity",
        "before_available",
        "after_available",
        "before_reserved",
        "after_reserved",
        "reference_type",
        "reference_id",
        "created_by",
    )
    list_filter = (
        "movement_type",
        "reference_type",
        "created_at",
    )
    search_fields = (
        "variant__sku",
        "variant__name",
        "variant__product__name",
        "reason",
        "reference_type",
        "reference_id",
        "created_by__email",
        "created_by__username",
    )
    readonly_fields = (
        "stock",
        "variant",
        "movement_type",
        "quantity",
        "before_available",
        "after_available",
        "before_reserved",
        "after_reserved",
        "reason",
        "reference_type",
        "reference_id",
        "created_by",
        "created_at",
    )
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Movement",
            {
                "fields": (
                    "created_at",
                    "stock",
                    "variant",
                    "movement_type",
                    "quantity",
                    "reason",
                )
            },
        ),
        (
            "Before / After",
            {
                "fields": (
                    "before_available",
                    "after_available",
                    "before_reserved",
                    "after_reserved",
                )
            },
        ),
        (
            "Reference",
            {
                "fields": (
                    "reference_type",
                    "reference_id",
                    "created_by",
                )
            },
        ),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            "stock",
            "variant",
            "variant__product",
            "created_by",
        )

    def sku(self, obj):
        return obj.variant.sku

    sku.short_description = "SKU"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser