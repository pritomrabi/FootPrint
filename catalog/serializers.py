from rest_framework import serializers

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


def get_hex_code(attribute_id, value):
    if not value:
        return None

    option = ProductAttributeOption.objects.filter(
        attribute_id=attribute_id,
        value__iexact=value,
    ).first()

    if option and option.hex_code:
        return option.hex_code

    return None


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


class CategorySerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "parent",
            "description",
            "image_url",
            "product_count",
            "sort_order",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.image)


class ProductVariantSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    current_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )
    has_sale_price = serializers.BooleanField(read_only=True)

    available_stock = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
    is_out_of_stock = serializers.SerializerMethodField()
    max_quantity = serializers.SerializerMethodField()
    stock_status = serializers.SerializerMethodField()

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "sku",
            "name",
            "slug",
            "regular_price",
            "sale_price",
            "current_price",
            "has_sale_price",
            "currency",
            "image_url",
            "is_default",
            "sort_order",
            "available_stock",
            "is_in_stock",
            "is_out_of_stock",
            "max_quantity",
            "stock_status",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.image)

    def get_stock(self, obj):
        try:
            return obj.inventory_stock
        except Exception:
            return None

    def get_available_stock(self, obj):
        stock = self.get_stock(obj)

        if stock is None:
            return 0

        return max(0, int(stock.available_to_sell or 0))

    def get_is_in_stock(self, obj):
        stock = self.get_stock(obj)

        if stock is None:
            return False

        return not stock.is_out_of_stock and stock.available_to_sell > 0

    def get_is_out_of_stock(self, obj):
        stock = self.get_stock(obj)

        if stock is None:
            return True

        return stock.is_out_of_stock

    def get_max_quantity(self, obj):
        return self.get_available_stock(obj)

    def get_stock_status(self, obj):
        stock = self.get_stock(obj)

        if stock is None:
            return "out_of_stock"

        if stock.is_out_of_stock:
            return "out_of_stock"

        if stock.is_low_stock:
            return "low_stock"

        return "in_stock"


class ProductMediaSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProductMedia
        fields = [
            "id",
            "variant",
            "media_type",
            "image_url",
            "video_url",
            "alt_text",
            "sort_order",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.image)


class ProductAttributeValueSerializer(serializers.ModelSerializer):
    attribute_name = serializers.CharField(source="attribute.name", read_only=True)
    attribute_slug = serializers.CharField(source="attribute.slug", read_only=True)
    hex_code = serializers.SerializerMethodField()

    class Meta:
        model = ProductAttributeValue
        fields = [
            "id",
            "attribute",
            "attribute_name",
            "attribute_slug",
            "value",
            "hex_code",
            "sort_order",
        ]

    def get_hex_code(self, obj):
        return get_hex_code(obj.attribute_id, obj.value)


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_slug = serializers.CharField(source="category.slug", read_only=True)

    primary_image_url = serializers.SerializerMethodField()
    price = serializers.SerializerMethodField()
    regular_price = serializers.SerializerMethodField()
    sale_price = serializers.SerializerMethodField()
    currency = serializers.SerializerMethodField()
    has_sale = serializers.SerializerMethodField()

    default_variant_id = serializers.SerializerMethodField()
    available_stock = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
    is_out_of_stock = serializers.SerializerMethodField()
    max_quantity = serializers.SerializerMethodField()
    stock_status = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "category_name",
            "category_slug",
            "primary_image_url",
            "price",
            "regular_price",
            "sale_price",
            "currency",
            "has_sale",
            "is_featured",
            "is_new_arrival",
            "is_best_seller",

            # Stock summary for product card/list API
            "default_variant_id",
            "available_stock",
            "is_in_stock",
            "is_out_of_stock",
            "max_quantity",
            "stock_status",
        ]

    def get_stock_for_variant(self, variant):
        if not variant:
            return None

        try:
            return variant.inventory_stock
        except Exception:
            return None

    def get_best_stock_variant_obj(self, obj):
        """
        Product card er jonno best variant select korbe.

        Priority:
        1. Active + default + in stock
        2. Active + first in stock
        3. Active + default, even if out of stock
        4. First active variant
        """
        variants = [
            variant
            for variant in obj.variants.all()
            if variant.is_active
        ]

        if not variants:
            return None

        in_stock_variants = []

        for variant in variants:
            stock = self.get_stock_for_variant(variant)

            if stock and stock.available_to_sell > 0 and not stock.is_out_of_stock:
                in_stock_variants.append(variant)

        if in_stock_variants:
            default_in_stock = next(
                (
                    variant
                    for variant in in_stock_variants
                    if variant.is_default
                ),
                None,
            )

            if default_in_stock:
                return default_in_stock

            return sorted(
                in_stock_variants,
                key=lambda variant: (variant.sort_order, variant.id),
            )[0]

        default_variant = next(
            (variant for variant in variants if variant.is_default),
            None,
        )

        if default_variant:
            return default_variant

        return sorted(
            variants,
            key=lambda variant: (variant.sort_order, variant.id),
        )[0]

    def get_default_variant_obj(self, obj):
        return self.get_best_stock_variant_obj(obj)

    def get_primary_image_url(self, obj):
        request = self.context.get("request")
        default_variant = self.get_best_stock_variant_obj(obj)

        if default_variant and default_variant.image:
            return build_absolute_media_url(request, default_variant.image)

        media_items = list(obj.media.all())

        image_media = next(
            (
                item
                for item in media_items
                if item.is_active
                and item.media_type == ProductMedia.MediaType.IMAGE
                and item.image
            ),
            None,
        )

        if image_media:
            return build_absolute_media_url(request, image_media.image)

        return None

    def get_price(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        return default_variant.current_price if default_variant else None

    def get_regular_price(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        return default_variant.regular_price if default_variant else None

    def get_sale_price(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        return default_variant.sale_price if default_variant else None

    def get_currency(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        return default_variant.currency if default_variant else "BDT"

    def get_has_sale(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        return default_variant.has_sale_price if default_variant else False

    def get_default_variant_id(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        return default_variant.id if default_variant else None

    def get_available_stock(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        stock = self.get_stock_for_variant(default_variant)

        if stock is None:
            return 0

        return max(0, int(stock.available_to_sell or 0))

    def get_is_in_stock(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        stock = self.get_stock_for_variant(default_variant)

        if stock is None:
            return False

        return not stock.is_out_of_stock and stock.available_to_sell > 0

    def get_is_out_of_stock(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        stock = self.get_stock_for_variant(default_variant)

        if stock is None:
            return True

        return stock.is_out_of_stock

    def get_max_quantity(self, obj):
        return self.get_available_stock(obj)

    def get_stock_status(self, obj):
        default_variant = self.get_best_stock_variant_obj(obj)
        stock = self.get_stock_for_variant(default_variant)

        if stock is None:
            return "out_of_stock"

        if stock.is_out_of_stock:
            return "out_of_stock"

        if stock.is_low_stock:
            return "low_stock"

        return "in_stock"

class ProductDetailSerializer(ProductListSerializer):
    variants = ProductVariantSerializer(many=True, read_only=True)
    media = ProductMediaSerializer(many=True, read_only=True)
    attribute_values = ProductAttributeValueSerializer(many=True, read_only=True)

    meta = serializers.SerializerMethodField()

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + [
            "short_description",
            "description",
            "material",
            "care_instruction",
            "variants",
            "media",
            "attribute_values",
            "meta",
            "updated_at",
        ]

    def get_meta(self, obj):
        return {
            "title": obj.meta_title or obj.name,
            "description": obj.meta_description or obj.short_description,
        }


class ProductCollectionSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = ProductCollection
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "image_url",
            "product_count",
            "sort_order",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.image)


class ProductAttributeSerializer(serializers.ModelSerializer):
    values = serializers.SerializerMethodField()

    class Meta:
        model = ProductAttribute
        fields = [
            "id",
            "name",
            "slug",
            "is_filterable",
            "sort_order",
            "values",
        ]

    def get_values(self, obj):
        values = (
            ProductAttributeValue.objects.filter(attribute=obj)
            .values_list("value", flat=True)
            .distinct()
            .order_by("value")
        )

        return [
            {
                "value": value,
                "hex_code": get_hex_code(obj.id, value),
            }
            for value in values
        ]