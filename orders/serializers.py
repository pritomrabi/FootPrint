from rest_framework import serializers

from .models import Order, OrderAddress, OrderItem, OrderStatusHistory


class CheckoutSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=160)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=30)

    division = serializers.CharField(max_length=100, required=False, allow_blank=True)
    city = serializers.CharField(max_length=100)
    area = serializers.CharField(max_length=120, required=False, allow_blank=True)
    address_line = serializers.CharField()
    post_code = serializers.CharField(max_length=20, required=False, allow_blank=True)
    delivery_note = serializers.CharField(required=False, allow_blank=True)

    payment_method = serializers.ChoiceField(
        choices=Order.PaymentMethod.choices,
        default=Order.PaymentMethod.COD,
    )

    customer_note = serializers.CharField(required=False, allow_blank=True)

    def validate_payment_method(self, value):
        if value != Order.PaymentMethod.COD:
            raise serializers.ValidationError("Only Cash on Delivery is available right now.")
        return value


class OrderAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderAddress
        fields = [
            "full_name",
            "phone",
            "email",
            "division",
            "city",
            "area",
            "address_line",
            "post_code",
            "delivery_note",
            "created_at",
        ]


class OrderItemSerializer(serializers.ModelSerializer):
    product_slug = serializers.CharField(source="product.slug", read_only=True)
    variant_slug = serializers.CharField(source="variant.slug", read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "product_slug",
            "variant",
            "variant_slug",
            "product_name",
            "variant_name",
            "sku",
            "image_url",
            "quantity",
            "unit_price",
            "line_subtotal",
            "campaign_code",
            "campaign_discount",
            "coupon_discount",
            "line_total",
            "created_at",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        image_url = obj.image_url or ""

        if not image_url:
            if obj.variant and obj.variant.image:
                image_url = obj.variant.image.url
            elif obj.product and getattr(obj.product, "primary_image", None):
                image_url = obj.product.primary_image.url

        if not image_url:
            return ""

        if image_url.startswith("http://") or image_url.startswith("https://"):
            return image_url

        if request:
            return request.build_absolute_uri(image_url)

        return image_url

class OrderStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_email = serializers.EmailField(source="changed_by.email", read_only=True)
    changed_by_name = serializers.CharField(source="changed_by.display_name", read_only=True)

    class Meta:
        model = OrderStatusHistory
        fields = [
            "id",
            "old_status",
            "new_status",
            "message",
            "changed_by",
            "changed_by_email",
            "changed_by_name",
            "created_at",
        ]


class OrderListSerializer(serializers.ModelSerializer):
    item_count = serializers.SerializerMethodField()
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "customer_name",
            "customer_email",
            "customer_phone",
            "status",
            "payment_method",
            "payment_status",
            "coupon_code",
            "subtotal",
            "campaign_discount",
            "coupon_discount",
            "delivery_fee",
            "shipping_discount",
            "total_discount",
            "total",
            "item_count",
            "items",
            "placed_at",
            "created_at",
            "updated_at",
        ]

    def get_item_count(self, obj):
        try:
            return sum(item.quantity for item in obj.items.all())
        except Exception:
            return 0



class OrderDetailSerializer(serializers.ModelSerializer):
    address = OrderAddressSerializer(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)

    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "user",
            "user_email",
            "customer_name",
            "customer_email",
            "customer_phone",
            "status",
            "payment_method",
            "payment_status",
            "coupon_code",
            "subtotal",
            "campaign_discount",
            "coupon_discount",
            "delivery_fee",
            "shipping_discount",
            "total_discount",
            "total",
            "customer_note",
            "admin_note",
            "placed_at",
            "confirmed_at",
            "cancelled_at",
            "created_at",
            "updated_at",
            "address",
            "items",
            "status_history",
        ]


class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.Status.choices)
    message = serializers.CharField(required=False, allow_blank=True)