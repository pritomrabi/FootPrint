from django.contrib import admin
from django.utils.html import format_html

from .models import (
    AdPlacement,
    AnnouncementBar,
    CampaignBlock,
    MarketingBanner,
    PromoSection,
)


class ImagePreviewMixin:
    def image_preview(self, obj):
        image = getattr(obj, "image", None)

        if image:
            return format_html(
                '<img src="{}" style="width: 110px; height: 78px; object-fit: cover; border-radius: 10px; border: 1px solid #ddd;" />',
                image.url,
            )

        return "No image"

    image_preview.short_description = "Image Preview"


class BannerMediaPreviewMixin:
    def media_preview(self, obj):
        if getattr(obj, "media_type", "") == MarketingBanner.MediaType.VIDEO:
            poster = getattr(obj, "video_poster", None)

            if poster:
                return format_html(
                    '<img src="{}" style="width: 120px; height: 78px; object-fit: cover; border-radius: 10px; border: 1px solid #ddd;" />'
                    '<div style="font-size: 11px; margin-top: 4px;">Video poster</div>',
                    poster.url,
                )

            if getattr(obj, "video", None):
                return format_html(
                    '<span style="display:inline-block; padding:6px 10px; border-radius:8px; background:#e8f0ff; color:#1f4f9c;">Video uploaded</span>'
                )

            return "No video"

        image = getattr(obj, "image", None)

        if image:
            return format_html(
                '<img src="{}" style="width: 120px; height: 78px; object-fit: cover; border-radius: 10px; border: 1px solid #ddd;" />',
                image.url,
            )

        return "No media"

    media_preview.short_description = "Media Preview"


@admin.register(AnnouncementBar)
class AnnouncementBarAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "message",
        "is_live_display",
        "is_active",
        "sort_order",
        "starts_at",
        "ends_at",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "starts_at",
        "ends_at",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "title",
        "message",
        "link_text",
        "link_url",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_active",
        "sort_order",
    )
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Content",
            {
                "fields": (
                    "title",
                    "message",
                    "link_text",
                    "link_url",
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
                    "sort_order",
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


@admin.register(MarketingBanner)
class MarketingBannerAdmin(BannerMediaPreviewMixin, admin.ModelAdmin):
    list_display = (
        "title",
        "placement",
        "media_type",
        "is_promotion",
        "link_type",
        "is_live_display",
        "is_active",
        "sort_order",
        "media_preview",
        "starts_at",
        "ends_at",
        "updated_at",
    )
    list_filter = (
        "placement",
        "media_type",
        "is_promotion",
        "link_type",
        "is_active",
        "starts_at",
        "ends_at",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "title",
        "subtitle",
        "description",
        "eyebrow",
        "trust_note",
        "button_text",
        "button_url",
        "secondary_button_text",
        "secondary_button_url",
        "coupon_code",
        "campaign_code",
        "product__name",
        "category__name",
        "collection__name",
    )
    readonly_fields = (
        "media_preview",
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_active",
        "sort_order",
    )
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Banner Content",
            {
                "fields": (
                    "title",
                    "subtitle",
                    "description",
                    "eyebrow",
                    "trust_note",
                    "is_promotion",
                )
            },
        ),
        (
            "Media",
            {
                "fields": (
                    "media_type",
                    "image",
                    "mobile_image",
                    "video",
                    "mobile_video",
                    "video_poster",
                    "media_preview",
                ),
                "description": (
                    "Image banner হলে image/mobile_image ব্যবহার করুন। "
                    "Video banner হলে video/mobile_video এবং optional video_poster ব্যবহার করুন।"
                ),
            },
        ),
        (
            "Placement",
            {
                "fields": (
                    "placement",
                )
            },
        ),
        (
            "Primary Button / Link",
            {
                "fields": (
                    "button_text",
                    "button_url",
                    "link_type",
                )
            },
        ),
        (
            "Secondary Button",
            {
                "fields": (
                    "secondary_button_text",
                    "secondary_button_url",
                )
            },
        ),
        (
            "Linked Object / Promotion",
            {
                "fields": (
                    "product",
                    "category",
                    "collection",
                    "coupon_code",
                    "campaign_code",
                ),
                "description": (
                    "Link type Product/Category/Collection/Coupon/Campaign হলে এখানে related field দিন। "
                    "Button URL দিলে সেটা priority পাবে।"
                ),
            },
        ),
        (
            "Schedule / Status",
            {
                "fields": (
                    "starts_at",
                    "ends_at",
                    "is_active",
                    "sort_order",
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


@admin.register(PromoSection)
class PromoSectionAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = (
        "title",
        "placement",
        "is_live_display",
        "is_active",
        "sort_order",
        "image_preview",
        "starts_at",
        "ends_at",
        "updated_at",
    )
    list_filter = (
        "placement",
        "is_active",
        "starts_at",
        "ends_at",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "title",
        "subtitle",
        "description",
        "button_text",
        "button_url",
        "products__name",
        "categories__name",
    )
    readonly_fields = (
        "image_preview",
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_active",
        "sort_order",
    )
    filter_horizontal = (
        "products",
        "categories",
    )
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Promo Content",
            {
                "fields": (
                    "title",
                    "subtitle",
                    "description",
                    "image",
                    "image_preview",
                    "placement",
                )
            },
        ),
        (
            "Linked Catalog Content",
            {
                "fields": (
                    "products",
                    "categories",
                )
            },
        ),
        (
            "Button",
            {
                "fields": (
                    "button_text",
                    "button_url",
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
                    "sort_order",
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


@admin.register(AdPlacement)
class AdPlacementAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "placement_key",
        "is_active",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "name",
        "placement_key",
        "description",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_active",
    )
    prepopulated_fields = {
        "placement_key": ("name",),
    }
    date_hierarchy = "created_at"


@admin.register(CampaignBlock)
class CampaignBlockAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = (
        "title",
        "campaign_code",
        "is_live_display",
        "is_active",
        "sort_order",
        "image_preview",
        "starts_at",
        "ends_at",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "starts_at",
        "ends_at",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "title",
        "campaign_code",
        "description",
        "button_text",
        "button_url",
    )
    readonly_fields = (
        "image_preview",
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_active",
        "sort_order",
    )
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Campaign Content",
            {
                "fields": (
                    "title",
                    "campaign_code",
                    "description",
                    "image",
                    "image_preview",
                )
            },
        ),
        (
            "Button",
            {
                "fields": (
                    "button_text",
                    "button_url",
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
                    "sort_order",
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