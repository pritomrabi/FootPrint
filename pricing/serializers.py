from decimal import Decimal

from rest_framework import serializers

from .models import Campaign, Coupon, CouponRedemption


class CartQuoteItemSerializer(serializers.Serializer):
    variant_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class CartQuoteRequestSerializer(serializers.Serializer):
    cart_items = CartQuoteItemSerializer(many=True)
    coupon_code = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
    )
    delivery_fee = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        allow_null=True,
    )


class CartQuoteLineSerializer(serializers.Serializer):
    variant_id = serializers.IntegerField()
    sku = serializers.CharField()
    product_name = serializers.CharField()
    variant_name = serializers.CharField()
    quantity = serializers.IntegerField()
    unit_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    line_subtotal = serializers.DecimalField(max_digits=10, decimal_places=2)
    campaign_code = serializers.SerializerMethodField()
    campaign_name = serializers.SerializerMethodField()
    campaign_discount = serializers.DecimalField(max_digits=10, decimal_places=2)
    line_total = serializers.DecimalField(max_digits=10, decimal_places=2)

    def get_campaign_code(self, obj):
        campaign = obj.get("campaign")
        return campaign.code if campaign else ""

    def get_campaign_name(self, obj):
        campaign = obj.get("campaign")
        return campaign.name if campaign else ""


class CartQuoteResponseSerializer(serializers.Serializer):
    lines = CartQuoteLineSerializer(many=True)

    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2)
    campaign_discount = serializers.DecimalField(max_digits=10, decimal_places=2)

    coupon_code = serializers.CharField(allow_blank=True)
    coupon_title = serializers.SerializerMethodField()
    coupon_discount = serializers.DecimalField(max_digits=10, decimal_places=2)
    coupon_error = serializers.CharField(allow_blank=True)

    delivery_fee = serializers.DecimalField(max_digits=10, decimal_places=2)
    shipping_discount = serializers.DecimalField(max_digits=10, decimal_places=2)
    payable_delivery_fee = serializers.DecimalField(max_digits=10, decimal_places=2)

    total_discount = serializers.DecimalField(max_digits=10, decimal_places=2)
    total = serializers.DecimalField(max_digits=10, decimal_places=2)

    def get_coupon_title(self, obj):
        coupon = obj.get("coupon")
        return coupon.title if coupon else ""


class CouponSerializer(serializers.ModelSerializer):
    total_redemptions = serializers.IntegerField(read_only=True)

    class Meta:
        model = Coupon
        fields = [
            "id",
            "code",
            "title",
            "description",
            "discount_type",
            "discount_value",
            "max_discount_amount",
            "minimum_order_amount",
            "usage_limit",
            "per_user_limit",
            "total_redemptions",
            "starts_at",
            "ends_at",
            "is_active",
            "created_at",
            "updated_at",
        ]


class PublicCouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = [
            "code",
            "title",
            "description",
            "discount_type",
            "discount_value",
            "max_discount_amount",
            "minimum_order_amount",
            "starts_at",
            "ends_at",
        ]


class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = [
            "id",
            "name",
            "code",
            "description",
            "discount_type",
            "discount_value",
            "max_discount_amount",
            "priority",
            "starts_at",
            "ends_at",
            "is_active",
            "created_at",
            "updated_at",
        ]


class PublicCampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = [
            "name",
            "code",
            "description",
            "discount_type",
            "discount_value",
            "max_discount_amount",
            "priority",
            "starts_at",
            "ends_at",
        ]


class CouponValidateSerializer(serializers.Serializer):
    coupon_code = serializers.CharField()
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2)


class CouponRedemptionSerializer(serializers.ModelSerializer):
    coupon_code = serializers.CharField(source="coupon.code", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = CouponRedemption
        fields = [
            "id",
            "coupon",
            "coupon_code",
            "user",
            "user_email",
            "order_reference",
            "discount_amount",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "coupon_code",
            "user_email",
            "created_at",
        ]