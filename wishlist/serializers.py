from rest_framework import serializers

from catalog.models import ProductMedia
from .models import WishlistItem


def build_absolute_media_url(request, file_obj):
    if not file_obj:
        return None

    try:
        url = file_obj.url
    except Exception:
        return None

    if request:
        return request.build_absolute_uri(url)

    return url


class WishlistInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    variant_id = serializers.IntegerField(required=False, allow_null=True)


class WishlistItemSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    variant_id = serializers.IntegerField(required=False, allow_null=True)

    product_name = serializers.SerializerMethodField()
    product_slug = serializers.SerializerMethodField()
    product_short_description = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    category_slug = serializers.SerializerMethodField()

    variant_name = serializers.SerializerMethodField()
    sku = serializers.SerializerMethodField()
    regular_price = serializers.SerializerMethodField()
    sale_price = serializers.SerializerMethodField()
    current_price = serializers.SerializerMethodField()
    currency = serializers.SerializerMethodField()

    image_url = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()

    def get_product(self, obj):
        if isinstance(obj, dict):
            return obj.get("product")
        return obj.product

    def get_variant(self, obj):
        if isinstance(obj, dict):
            return obj.get("variant")
        return obj.variant

    def get_product_name(self, obj):
        product = self.get_product(obj)
        return product.name if product else ""

    def get_product_slug(self, obj):
        product = self.get_product(obj)
        return product.slug if product else ""

    def get_product_short_description(self, obj):
        product = self.get_product(obj)
        return product.short_description if product else ""

    def get_category_name(self, obj):
        product = self.get_product(obj)
        return product.category.name if product and product.category else ""

    def get_category_slug(self, obj):
        product = self.get_product(obj)
        return product.category.slug if product and product.category else ""

    def get_variant_name(self, obj):
        variant = self.get_variant(obj)
        return variant.name if variant else ""

    def get_sku(self, obj):
        variant = self.get_variant(obj)
        return variant.sku if variant else ""

    def get_regular_price(self, obj):
        variant = self.get_variant(obj)

        if variant:
            return variant.regular_price

        product = self.get_product(obj)
        default_variant = getattr(product, "default_variant", None) if product else None

        return default_variant.regular_price if default_variant else None

    def get_sale_price(self, obj):
        variant = self.get_variant(obj)

        if variant:
            return variant.sale_price

        product = self.get_product(obj)
        default_variant = getattr(product, "default_variant", None) if product else None

        return default_variant.sale_price if default_variant else None

    def get_current_price(self, obj):
        variant = self.get_variant(obj)

        if variant:
            return variant.current_price

        product = self.get_product(obj)
        default_variant = getattr(product, "default_variant", None) if product else None

        return default_variant.current_price if default_variant else None

    def get_currency(self, obj):
        variant = self.get_variant(obj)

        if variant:
            return variant.currency

        product = self.get_product(obj)
        default_variant = getattr(product, "default_variant", None) if product else None

        return default_variant.currency if default_variant else "BDT"

    def get_image_url(self, obj):
        request = self.context.get("request")
        product = self.get_product(obj)
        variant = self.get_variant(obj)

        if variant and variant.image:
            return build_absolute_media_url(request, variant.image)

        if product:
            media = (
                product.media.filter(
                    is_active=True,
                    media_type=ProductMedia.MediaType.IMAGE,
                    image__isnull=False,
                )
                .order_by("sort_order", "id")
                .first()
            )

            if media and media.image:
                return build_absolute_media_url(request, media.image)

        return None

    def get_created_at(self, obj):
        if isinstance(obj, WishlistItem):
            return obj.created_at

        return None


class WishlistResponseSerializer(serializers.Serializer):
    wishlist_count = serializers.IntegerField()
    wishlist_product_ids = serializers.ListField(child=serializers.IntegerField())
    wishlist_variant_ids = serializers.ListField(child=serializers.IntegerField())
    items = WishlistItemSerializer(many=True)


class WishlistToggleResponseSerializer(serializers.Serializer):
    status = serializers.CharField()
    added = serializers.BooleanField()
    removed = serializers.BooleanField()
    wishlist = WishlistResponseSerializer()