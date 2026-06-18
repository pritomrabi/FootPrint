from rest_framework import serializers

from catalog.models import ProductMedia
from pricing.serializers import CartQuoteResponseSerializer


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


class CartItemInputSerializer(serializers.Serializer):
    variant_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class CartItemUpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=0)


class CartCouponSerializer(serializers.Serializer):
    coupon_code = serializers.CharField(required=True, allow_blank=False)


class CartItemSerializer(serializers.Serializer):
    variant_id = serializers.IntegerField()
    quantity = serializers.IntegerField()

    product_id = serializers.SerializerMethodField()
    product_name = serializers.SerializerMethodField()
    product_slug = serializers.SerializerMethodField()

    variant_name = serializers.SerializerMethodField()
    sku = serializers.SerializerMethodField()

    regular_price = serializers.SerializerMethodField()
    sale_price = serializers.SerializerMethodField()
    current_price = serializers.SerializerMethodField()
    currency = serializers.SerializerMethodField()

    image_url = serializers.SerializerMethodField()

    def get_variant(self, obj):
        return obj.get("variant")

    def get_product_id(self, obj):
        variant = self.get_variant(obj)
        return variant.product.id if variant and variant.product else None

    def get_product_name(self, obj):
        variant = self.get_variant(obj)
        return variant.product.name if variant and variant.product else ""

    def get_product_slug(self, obj):
        variant = self.get_variant(obj)
        return variant.product.slug if variant and variant.product else ""

    def get_variant_name(self, obj):
        variant = self.get_variant(obj)
        return variant.name if variant else ""

    def get_sku(self, obj):
        variant = self.get_variant(obj)
        return variant.sku if variant else ""

    def get_regular_price(self, obj):
        variant = self.get_variant(obj)
        return variant.regular_price if variant else None

    def get_sale_price(self, obj):
        variant = self.get_variant(obj)
        return variant.sale_price if variant else None

    def get_current_price(self, obj):
        variant = self.get_variant(obj)
        return variant.current_price if variant else None

    def get_currency(self, obj):
        variant = self.get_variant(obj)
        return variant.currency if variant else "BDT"

    def get_image_url(self, obj):
        request = self.context.get("request")
        variant = self.get_variant(obj)

        if not variant:
            return None

        if variant.image:
            return build_absolute_media_url(request, variant.image)

        product = variant.product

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


class CartResponseSerializer(serializers.Serializer):
    cart_count = serializers.IntegerField()
    coupon_code = serializers.CharField(allow_blank=True)
    items = CartItemSerializer(many=True)
    quote = CartQuoteResponseSerializer()

