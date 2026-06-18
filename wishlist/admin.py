from django.contrib import admin

from .models import Wishlist, WishlistItem


class WishlistItemInline(admin.TabularInline):
    model = WishlistItem
    extra = 0
    fields = (
        "product",
        "variant",
        "created_at",
    )
    readonly_fields = (
        "created_at",
    )


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "item_count",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "created_at",
        "updated_at",
    )
    search_fields = (
        "user__email",
        "user__username",
        "user__first_name",
        "user__last_name",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    inlines = [
        WishlistItemInline,
    ]

    def item_count(self, obj):
        return obj.items.count()

    item_count.short_description = "Items"


@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = (
        "wishlist",
        "user_display",
        "product",
        "variant",
        "created_at",
    )
    list_filter = (
        "created_at",
        "product__category",
    )
    search_fields = (
        "wishlist__user__email",
        "wishlist__user__username",
        "wishlist__user__first_name",
        "wishlist__user__last_name",
        "product__name",
        "product__slug",
        "variant__sku",
        "variant__name",
    )
    readonly_fields = (
        "created_at",
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            "wishlist",
            "wishlist__user",
            "product",
            "variant",
            "product__category",
        )

    def user_display(self, obj):
        return obj.wishlist.user

    user_display.short_description = "User"