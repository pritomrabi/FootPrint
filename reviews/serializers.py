from rest_framework import serializers

from orders.models import OrderItem
from .models import ProductReview, ReviewImage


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


class ReviewImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ReviewImage
        fields = [
            "id",
            "image_url",
            "alt_text",
            "created_at",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.image)


class ProductReviewSerializer(serializers.ModelSerializer):
    images = ReviewImageSerializer(many=True, read_only=True)

    product_name = serializers.CharField(source="product.name", read_only=True)
    product_slug = serializers.CharField(source="product.slug", read_only=True)

    variant_name = serializers.CharField(source="variant.name", read_only=True)
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)

    order_number = serializers.CharField(source="order.order_number", read_only=True)

    class Meta:
        model = ProductReview
        fields = [
            "id",
            "product",
            "product_name",
            "product_slug",
            "variant",
            "variant_name",
            "variant_sku",
            "order",
            "order_number",
            "order_item",
            "rating",
            "title",
            "comment",
            "customer_name",
            "status",
            "source",
            "is_verified_purchase",
            "is_featured",
            "approved_at",
            "created_at",
            "updated_at",
            "images",
        ]


class PublicProductReviewSerializer(serializers.ModelSerializer):
    images = ReviewImageSerializer(many=True, read_only=True)

    variant_name = serializers.CharField(source="variant.name", read_only=True)

    class Meta:
        model = ProductReview
        fields = [
            "id",
            "rating",
            "title",
            "comment",
            "customer_name",
            "variant_name",
            "is_verified_purchase",
            "is_featured",
            "approved_at",
            "created_at",
            "images",
        ]


class ReviewSummarySerializer(serializers.Serializer):
    average_rating = serializers.FloatField()
    review_count = serializers.IntegerField()
    rating_breakdown = serializers.DictField()


class ReviewableOrderItemSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)

    product_id = serializers.IntegerField(source="product.id", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_slug = serializers.CharField(source="product.slug", read_only=True)

    variant_id = serializers.IntegerField(source="variant.id", read_only=True)
    variant_name = serializers.CharField(source="variant.name", read_only=True)
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "order_number",
            "product_id",
            "product_name",
            "product_slug",
            "variant_id",
            "variant_name",
            "variant_sku",
            "quantity",
            "unit_price",
            "line_total",
            "created_at",
        ]


class ReviewCreateSerializer(serializers.Serializer):
    order_item_id = serializers.IntegerField(required=False)
    rating = serializers.IntegerField(min_value=1, max_value=5)
    title = serializers.CharField(max_length=180)
    comment = serializers.CharField()


class ReviewStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            ProductReview.Status.APPROVED,
            ProductReview.Status.REJECTED,
            ProductReview.Status.SPAM,
        ]
    )
    note = serializers.CharField(required=False, allow_blank=True)