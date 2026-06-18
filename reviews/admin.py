from django.contrib import admin
from django.utils import timezone

from .models import ProductReview, ReviewImage


class ReviewImageInline(admin.TabularInline):
    model = ReviewImage
    extra = 0
    fields = (
        "image",
        "alt_text",
        "created_at",
    )
    readonly_fields = (
        "created_at",
    )


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "product",
        "variant",
        "rating",
        "status",
        "source",
        "is_verified_purchase",
        "is_featured",
        "customer_name",
        "created_at",
    )
    list_filter = (
        "status",
        "source",
        "rating",
        "is_verified_purchase",
        "is_featured",
        "created_at",
        "approved_at",
    )
    search_fields = (
        "product__name",
        "variant__name",
        "variant__sku",
        "order__order_number",
        "customer_name",
        "customer_email",
        "title",
        "comment",
    )
    readonly_fields = (
        "approved_at",
        "created_at",
        "updated_at",
    )
    list_editable = (
        "status",
        "is_featured",
    )
    inlines = [
        ReviewImageInline,
    ]
    actions = [
        "approve_reviews",
        "reject_reviews",
        "mark_spam",
        "mark_featured",
        "unmark_featured",
    ]

    fieldsets = (
        (
            "Review",
            {
                "fields": (
                    "product",
                    "variant",
                    "order",
                    "order_item",
                    "user",
                    "rating",
                    "title",
                    "comment",
                )
            },
        ),
        (
            "Customer",
            {
                "fields": (
                    "customer_name",
                    "customer_email",
                )
            },
        ),
        (
            "Moderation",
            {
                "fields": (
                    "status",
                    "source",
                    "is_verified_purchase",
                    "is_featured",
                    "admin_note",
                )
            },
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "approved_at",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            "product",
            "variant",
            "order",
            "order_item",
            "user",
        )

    def approve_reviews(self, request, queryset):
        queryset.update(
            status=ProductReview.Status.APPROVED,
            approved_at=timezone.now(),
        )

    def reject_reviews(self, request, queryset):
        queryset.update(status=ProductReview.Status.REJECTED)

    def mark_spam(self, request, queryset):
        queryset.update(status=ProductReview.Status.SPAM)

    def mark_featured(self, request, queryset):
        queryset.update(is_featured=True)

    def unmark_featured(self, request, queryset):
        queryset.update(is_featured=False)

    approve_reviews.short_description = "Approve selected reviews"
    reject_reviews.short_description = "Reject selected reviews"
    mark_spam.short_description = "Mark selected reviews as spam"
    mark_featured.short_description = "Mark selected reviews as featured"
    unmark_featured.short_description = "Remove featured from selected reviews"


@admin.register(ReviewImage)
class ReviewImageAdmin(admin.ModelAdmin):
    list_display = (
        "review",
        "image",
        "alt_text",
        "created_at",
    )
    search_fields = (
        "review__product__name",
        "review__title",
        "alt_text",
    )
    readonly_fields = (
        "created_at",
    )