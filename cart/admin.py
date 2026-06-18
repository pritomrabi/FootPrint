from django.contrib import admin

from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    fields = (
        "variant",
        "quantity",
        "created_at",
        "updated_at",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "session_key",
        "coupon_code",
        "is_active",
        "item_count",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "user__email",
        "user__username",
        "session_key",
        "coupon_code",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    inlines = [
        CartItemInline,
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("user").prefetch_related("items")

    def item_count(self, obj):
        return obj.items.count()

    item_count.short_description = "Items"


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = (
        "cart",
        "variant",
        "sku",
        "product_name",
        "quantity",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "created_at",
        "updated_at",
    )
    search_fields = (
        "cart__session_key",
        "cart__user__email",
        "cart__user__username",
        "variant__sku",
        "variant__name",
        "variant__product__name",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            "cart",
            "cart__user",
            "variant",
            "variant__product",
        )

    def sku(self, obj):
        return obj.variant.sku

    sku.short_description = "SKU"

    def product_name(self, obj):
        return obj.variant.product.name

    product_name.short_description = "Product"