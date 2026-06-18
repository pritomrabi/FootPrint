from django.contrib import admin

from .models import PolicyPage, PolicySection


class PolicySectionInline(admin.StackedInline):
    model = PolicySection
    extra = 0
    fields = (
        "section_id",
        "title",
        "content",
        "list_items",
        "sort_order",
        "is_active",
    )


@admin.register(PolicyPage)
class PolicyPageAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "slug",
        "status",
        "is_active",
        "sort_order",
        "last_updated",
        "updated_at",
    )
    list_editable = (
        "status",
        "is_active",
        "sort_order",
    )
    list_filter = (
        "status",
        "is_active",
        "last_updated",
        "created_at",
    )
    search_fields = (
        "title",
        "slug",
        "nav_label",
        "description",
    )
    prepopulated_fields = {
        "slug": ("title",),
    }
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    inlines = [
        PolicySectionInline,
    ]

    fieldsets = (
        (
            "Policy Info",
            {
                "fields": (
                    "title",
                    "slug",
                    "nav_label",
                    "eyebrow",
                    "description",
                    "intro_note",
                )
            },
        ),
        (
            "CTA",
            {
                "fields": (
                    "cta_title",
                    "cta_description",
                    "cta_primary_label",
                    "cta_primary_href",
                    "cta_secondary_label",
                    "cta_secondary_href",
                )
            },
        ),
        (
            "Publishing",
            {
                "fields": (
                    "status",
                    "is_active",
                    "sort_order",
                    "last_updated",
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


@admin.register(PolicySection)
class PolicySectionAdmin(admin.ModelAdmin):
    list_display = (
        "policy",
        "title",
        "section_id",
        "sort_order",
        "is_active",
        "updated_at",
    )
    list_editable = (
        "sort_order",
        "is_active",
    )
    list_filter = (
        "policy",
        "is_active",
        "created_at",
    )
    search_fields = (
        "policy__title",
        "title",
        "section_id",
        "content",
        "list_items",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )