from django.contrib import admin

from .models import Campaign, Coupon, CouponRedemption


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "discount_type",
        "discount_value",
        "max_discount_amount",
        "priority",
        "is_live_display",
        "is_active",
        "starts_at",
        "ends_at",
        "updated_at",
    )
    list_filter = (
        "discount_type",
        "is_active",
        "starts_at",
        "ends_at",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "name",
        "code",
        "description",
        "products__name",
        "categories__name",
        "collections__name",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_editable = (
        "priority",
        "is_active",
    )
    filter_horizontal = (
        "products",
        "categories",
        "collections",
    )
    prepopulated_fields = {
        "code": ("name",),
    }
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Campaign Info",
            {
                "fields": (
                    "name",
                    "code",
                    "description",
                    "priority",
                )
            },
        ),
        (
            "Discount Rule",
            {
                "fields": (
                    "discount_type",
                    "discount_value",
                    "max_discount_amount",
                )
            },
        ),
        (
            "Applies To",
            {
                "fields": (
                    "products",
                    "categories",
                    "collections",
                )
            },
        ),
        (
            "Schedule / Status",
            {
                "fields": (
                    "starts_at",
                    "ends_at",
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

    def is_live_display(self, obj):
        return obj.is_live

    is_live_display.boolean = True
    is_live_display.short_description = "Live"


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "title",
        "discount_type",
        "discount_value",
        "max_discount_amount",
        "minimum_order_amount",
        "usage_limit",
        "per_user_limit",
        "redemption_count",
        "is_live_display",
        "is_active",
        "starts_at",
        "ends_at",
        "updated_at",
    )
    list_filter = (
        "discount_type",
        "is_active",
        "starts_at",
        "ends_at",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "code",
        "title",
        "description",
        "products__name",
        "categories__name",
        "collections__name",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
        "redemption_count",
    )
    list_editable = (
        "is_active",
    )
    filter_horizontal = (
        "products",
        "categories",
        "collections",
    )
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Coupon Info",
            {
                "fields": (
                    "code",
                    "title",
                    "description",
                )
            },
        ),
        (
            "Discount Rule",
            {
                "fields": (
                    "discount_type",
                    "discount_value",
                    "max_discount_amount",
                    "minimum_order_amount",
                )
            },
        ),
        (
            "Usage Limits",
            {
                "fields": (
                    "usage_limit",
                    "per_user_limit",
                    "redemption_count",
                )
            },
        ),
        (
            "Applies To",
            {
                "fields": (
                    "products",
                    "categories",
                    "collections",
                )
            },
        ),
        (
            "Schedule / Status",
            {
                "fields": (
                    "starts_at",
                    "ends_at",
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

    def is_live_display(self, obj):
        return obj.is_live

    is_live_display.boolean = True
    is_live_display.short_description = "Live"

    def redemption_count(self, obj):
        if not obj.pk:
            return 0
        return obj.redemptions.count()

    redemption_count.short_description = "Redemptions"


@admin.register(CouponRedemption)
class CouponRedemptionAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "coupon",
        "coupon_code",
        "user",
        "order_reference",
        "discount_amount",
    )
    list_filter = (
        "coupon",
        "created_at",
    )
    search_fields = (
        "coupon__code",
        "coupon__title",
        "order_reference",
        "user__email",
        "user__username",
    )
    readonly_fields = (
        "coupon",
        "user",
        "order_reference",
        "discount_amount",
        "created_at",
    )
    date_hierarchy = "created_at"

    def coupon_code(self, obj):
        return obj.coupon.code

    coupon_code.short_description = "Code"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser