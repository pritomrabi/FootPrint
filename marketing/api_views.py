from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    AnnouncementBar,
    MarketingBanner,
    PromoSection,
    AdPlacement,
    CampaignBlock,
)
from .selectors import (
    get_active_announcements,
    get_active_campaign_blocks,
    get_active_promo_sections,
    get_banners_by_placement,
    get_homepage_hero_banners,
    get_marketing_context,
    get_product_detail_banners,
    get_shop_top_banners,
)
from .serializers import (
    AnnouncementBarSerializer,
    MarketingBannerSerializer,
    PromoSectionSerializer,
    AdPlacementSerializer,
    CampaignBlockSerializer,
)


class AnnouncementBarListAPIView(ListAPIView):
    serializer_class = AnnouncementBarSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_active_announcements()


class MarketingBannerListAPIView(ListAPIView):
    serializer_class = MarketingBannerSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        placement = self.request.query_params.get("placement")

        if placement:
            return get_banners_by_placement(placement)

        return MarketingBanner.objects.filter(is_active=True).select_related(
            "product",
            "category",
            "collection",
        ).order_by("placement", "sort_order", "-created_at")


class MarketingBannerDetailAPIView(RetrieveAPIView):
    serializer_class = MarketingBannerSerializer
    permission_classes = [AllowAny]
    lookup_field = "pk"

    def get_queryset(self):
        return MarketingBanner.objects.select_related(
            "product",
            "category",
            "collection",
        ).filter(is_active=True)


class HomepageHeroBannerListAPIView(ListAPIView):
    serializer_class = MarketingBannerSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_homepage_hero_banners()


class ShopTopBannerListAPIView(ListAPIView):
    serializer_class = MarketingBannerSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_shop_top_banners()


class ProductDetailBannerListAPIView(ListAPIView):
    serializer_class = MarketingBannerSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        product_slug = self.request.query_params.get("product")

        if not product_slug:
            return get_product_detail_banners(product=None)

        from catalog.models import Product

        product = Product.objects.filter(
            slug=product_slug,
            is_active=True,
        ).first()

        return get_product_detail_banners(product=product)


class PromoSectionListAPIView(ListAPIView):
    serializer_class = PromoSectionSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        placement = self.request.query_params.get("placement")
        return get_active_promo_sections(placement=placement)


class CampaignBlockListAPIView(ListAPIView):
    serializer_class = CampaignBlockSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_active_campaign_blocks()


class MarketingBootstrapAPIView(APIView):
    """
    Frontend er jonno combined marketing endpoint.
    Home page e ek call e announcement + hero + promo + campaign paben.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        context = get_marketing_context()

        data = {
            "announcements": AnnouncementBarSerializer(
                context["announcements"],
                many=True,
                context={"request": request},
            ).data,
            "homepage_hero_banners": MarketingBannerSerializer(
                context["homepage_hero_banners"],
                many=True,
                context={"request": request},
            ).data,
            "shop_top_banners": MarketingBannerSerializer(
                context["shop_top_banners"],
                many=True,
                context={"request": request},
            ).data,
            "homepage_promo_sections": PromoSectionSerializer(
                context["homepage_promo_sections"],
                many=True,
                context={"request": request},
            ).data,
            "shop_promo_sections": PromoSectionSerializer(
                context["shop_promo_sections"],
                many=True,
                context={"request": request},
            ).data,
            "campaign_blocks": CampaignBlockSerializer(
                context["campaign_blocks"],
                many=True,
                context={"request": request},
            ).data,
        }

        return Response(data, status=status.HTTP_200_OK)


class AdPlacementAdminListAPIView(ListAPIView):
    serializer_class = AdPlacementSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return AdPlacement.objects.all().order_by("placement_key")


class MarketingBannerAdminListAPIView(ListAPIView):
    serializer_class = MarketingBannerSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return MarketingBanner.objects.select_related(
            "product",
            "category",
            "collection",
        ).all().order_by("placement", "sort_order", "-created_at")


class PromoSectionAdminListAPIView(ListAPIView):
    serializer_class = PromoSectionSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return PromoSection.objects.prefetch_related(
            "products",
            "categories",
        ).all().order_by("placement", "sort_order", "-created_at")


class CampaignBlockAdminListAPIView(ListAPIView):
    serializer_class = CampaignBlockSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return CampaignBlock.objects.all().order_by("sort_order", "-created_at")