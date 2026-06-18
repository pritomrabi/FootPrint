from django.contrib import admin

from .models import (
    Category,
    Product,
    ProductAttribute,
    ProductAttributeOption,
    ProductAttributeValue,
    ProductCollection,
    ProductMedia,
    ProductVariant,
)


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = (
        "sku",
        "name",
        "slug",
        "regular_price",
        "sale_price",
        "currency",
        "image",
        "is_default",
        "is_active",
        "sort_order",
    )
    readonly_fields = ()
    prepopulated_fields = {"slug": ("name",)}


class ProductMediaInline(admin.TabularInline):
    model = ProductMedia
    extra = 1
    fields = (
        "variant",
        "media_type",
        "image",
        "video_url",
        "alt_text",
        "sort_order",
        "is_active",
    )


class ProductAttributeValueInline(admin.TabularInline):
    model = ProductAttributeValue
    extra = 9
    fields = (
        "variant",
        "attribute",
        "value",
        "sort_order",
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "parent",
        "is_active",
        "sort_order",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "parent",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "name",
        "slug",
        "description",
        "parent__name",
    )
    prepopulated_fields = {
        "slug": ("name",),
    }
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_active",
        "sort_order",
    )

    fieldsets = (
        (
            "Category Info",
            {
                "fields": (
                    "name",
                    "slug",
                    "parent",
                    "description",
                    "image",
                )
            },
        ),
        (
            "Status / Sorting",
            {
                "fields": (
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


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "is_active",
        "is_featured",
        "is_new_arrival",
        "is_best_seller",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "is_featured",
        "is_new_arrival",
        "is_best_seller",
        "category",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "name",
        "slug",
        "short_description",
        "description",
        "material",
        "category__name",
    )
    prepopulated_fields = {
        "slug": ("name",),
    }
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_active",
        "is_featured",
        "is_new_arrival",
        "is_best_seller",
    )
    inlines = [
        ProductVariantInline,
        ProductMediaInline,
        ProductAttributeValueInline,
    ]

    fieldsets = (
        (
            "Basic Info",
            {
                "fields": (
                    "category",
                    "name",
                    "slug",
                    "short_description",
                    "description",
                )
            },
        ),
        (
            "Product Details",
            {
                "fields": (
                    "material",
                    "care_instruction",
                )
            },
        ),
        (
            "Status / Badges",
            {
                "fields": (
                    "is_active",
                    "is_featured",
                    "is_new_arrival",
                    "is_best_seller",
                )
            },
        ),
        (
            "SEO",
            {
                "fields": (
                    "meta_title",
                    "meta_description",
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


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = (
        "sku",
        "product",
        "name",
        "regular_price",
        "sale_price",
        "currency",
        "is_default",
        "is_active",
        "sort_order",
        "updated_at",
    )
    list_filter = (
        "is_active",
        "is_default",
        "currency",
        "product__category",
        "created_at",
        "updated_at",
    )
    search_fields = (
        "sku",
        "name",
        "slug",
        "product__name",
        "product__slug",
    )
    prepopulated_fields = {
        "slug": ("name",),
    }
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_default",
        "is_active",
        "sort_order",
    )

    fieldsets = (
        (
            "Variant Info",
            {
                "fields": (
                    "product",
                    "sku",
                    "name",
                    "slug",
                    "image",
                )
            },
        ),
        (
            "Pricing",
            {
                "fields": (
                    "regular_price",
                    "sale_price",
                    "cost_price",
                    "currency",
                )
            },
        ),
        (
            "Status / Sorting",
            {
                "fields": (
                    "is_default",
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


@admin.register(ProductMedia)
class ProductMediaAdmin(admin.ModelAdmin):
    list_display = (
        "product",
        "variant",
        "media_type",
        "alt_text",
        "is_active",
        "sort_order",
        "created_at",
    )
    list_filter = (
        "media_type",
        "is_active",
        "created_at",
    )
    search_fields = (
        "product__name",
        "variant__sku",
        "variant__name",
        "alt_text",
        "video_url",
    )
    readonly_fields = (
        "created_at",
    )
    list_editable = (
        "is_active",
        "sort_order",
    )


@admin.register(ProductAttribute)
class ProductAttributeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "is_filterable",
        "sort_order",
    )
    list_filter = (
        "is_filterable",
    )
    search_fields = (
        "name",
        "slug",
    )
    prepopulated_fields = {
        "slug": ("name",),
    }
    list_editable = (
        "is_filterable",
        "sort_order",
    )


@admin.register(ProductAttributeValue)
class ProductAttributeValueAdmin(admin.ModelAdmin):
    list_display = (
        "attribute",
        "value",
        "product",
        "variant",
        "sort_order",
    )
    list_filter = (
        "attribute",
    )
    search_fields = (
        "attribute__name",
        "value",
        "product__name",
        "variant__sku",
        "variant__name",
    )
    list_editable = (
        "sort_order",
    )


@admin.register(ProductAttributeOption)
class ProductAttributeOptionAdmin(admin.ModelAdmin):
    list_display = (
        "attribute",
        "value",
        "hex_code",
        "sort_order",
    )
    list_filter = (
        "attribute",
    )
    search_fields = (
        "value",
        "attribute__name",
    )
    list_editable = (
        "hex_code",
        "sort_order",
    )


@admin.register(ProductCollection)
class ProductCollectionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "is_active",
        "sort_order",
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
        "slug",
        "description",
        "products__name",
    )
    prepopulated_fields = {
        "slug": ("name",),
    }
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    list_editable = (
        "is_active",
        "sort_order",
    )
    filter_horizontal = (
        "products",
    )

    fieldsets = (
        (
            "Collection Info",
            {
                "fields": (
                    "name",
                    "slug",
                    "description",
                    "image",
                    "products",
                )
            },
        ),
        (
            "Status / Sorting",
            {
                "fields": (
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