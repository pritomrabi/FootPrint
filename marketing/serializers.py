from rest_framework import serializers

from .models import (
    AnnouncementBar,
    MarketingBanner,
    PromoSection,
    AdPlacement,
    CampaignBlock,
)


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


class AnnouncementBarSerializer(serializers.ModelSerializer):
    target_url = serializers.SerializerMethodField()

    class Meta:
        model = AnnouncementBar
        fields = [
            "id",
            "title",
            "message",
            "link_text",
            "link_url",
            "target_url",
            "sort_order",
            "starts_at",
            "ends_at",
        ]

    def get_target_url(self, obj):
        return obj.get_target_url()


class MarketingBannerSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    mobile_image_url = serializers.SerializerMethodField()

    video_url = serializers.SerializerMethodField()
    mobile_video_url = serializers.SerializerMethodField()
    poster_url = serializers.SerializerMethodField()

    target_url = serializers.SerializerMethodField()

    product_slug = serializers.CharField(source="product.slug", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)

    category_slug = serializers.CharField(source="category.slug", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)

    collection_slug = serializers.CharField(source="collection.slug", read_only=True)
    collection_name = serializers.CharField(source="collection.name", read_only=True)

    primary_cta = serializers.SerializerMethodField()
    secondary_cta = serializers.SerializerMethodField()

    class Meta:
        model = MarketingBanner
        fields = [
            "id",
            "title",
            "subtitle",
            "description",
            "eyebrow",
            "trust_note",
            "is_promotion",
            "media_type",
            "image_url",
            "mobile_image_url",
            "video_url",
            "mobile_video_url",
            "poster_url",
            "placement",
            "button_text",
            "button_url",
            "secondary_button_text",
            "secondary_button_url",
            "primary_cta",
            "secondary_cta",
            "target_url",
            "link_type",
            "product",
            "product_slug",
            "product_name",
            "category",
            "category_slug",
            "category_name",
            "collection",
            "collection_slug",
            "collection_name",
            "coupon_code",
            "campaign_code",
            "sort_order",
            "starts_at",
            "ends_at",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.image)

    def get_mobile_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.mobile_image)

    def get_video_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.video)

    def get_mobile_video_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.mobile_video)

    def get_poster_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.video_poster)

    def get_target_url(self, obj):
        return obj.get_target_url()

    def get_primary_cta(self, obj):
        if not obj.button_text and not obj.get_target_url():
            return None

        return {
            "label": obj.button_text or "Shop Now",
            "href": obj.get_target_url(),
        }

    def get_secondary_cta(self, obj):
        if not obj.secondary_button_text and not obj.secondary_button_url:
            return None

        return {
            "label": obj.secondary_button_text,
            "href": obj.secondary_button_url or "#",
        }


class PromoSectionSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    target_url = serializers.SerializerMethodField()

    product_slugs = serializers.SerializerMethodField()
    category_slugs = serializers.SerializerMethodField()

    class Meta:
        model = PromoSection
        fields = [
            "id",
            "title",
            "subtitle",
            "description",
            "image_url",
            "placement",
            "product_slugs",
            "category_slugs",
            "button_text",
            "button_url",
            "target_url",
            "sort_order",
            "starts_at",
            "ends_at",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.image)

    def get_target_url(self, obj):
        return obj.get_target_url()

    def get_product_slugs(self, obj):
        return list(obj.products.all().values_list("slug", flat=True))

    def get_category_slugs(self, obj):
        return list(obj.categories.all().values_list("slug", flat=True))


class AdPlacementSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdPlacement
        fields = [
            "id",
            "name",
            "placement_key",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]


class CampaignBlockSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    target_url = serializers.SerializerMethodField()

    class Meta:
        model = CampaignBlock
        fields = [
            "id",
            "title",
            "campaign_code",
            "description",
            "image_url",
            "button_text",
            "button_url",
            "target_url",
            "sort_order",
            "starts_at",
            "ends_at",
        ]

    def get_image_url(self, obj):
        request = self.context.get("request")
        return build_absolute_media_url(request, obj.image)

    def get_target_url(self, obj):
        return obj.get_target_url()