from django.core.exceptions import ValidationError

from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Campaign, Coupon, CouponRedemption
from .selectors import get_active_campaigns, get_active_coupons, get_coupon_by_code
from .serializers import (
    CampaignSerializer,
    CartQuoteRequestSerializer,
    CartQuoteResponseSerializer,
    CouponRedemptionSerializer,
    CouponSerializer,
    CouponValidateSerializer,
    PublicCampaignSerializer,
    PublicCouponSerializer,
)
from .services import calculate_cart_quote, validate_coupon


class CartQuoteAPIView(APIView):
    """
    Frontend cart/checkout page er jonno main pricing API.

    POST /api/pricing/quote/

    Body:
    {
        "cart_items": [
            {"variant_id": 1, "quantity": 2}
        ],
        "coupon_code": "WELCOME10",
        "delivery_fee": "80"
    }
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CartQuoteRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        validated_data = serializer.validated_data

        quote = calculate_cart_quote(
            cart_items=validated_data.get("cart_items", []),
            coupon_code=validated_data.get("coupon_code") or "",
            user=request.user,
            delivery_fee=validated_data.get("delivery_fee"),
        )

        response_serializer = CartQuoteResponseSerializer(quote)

        return Response(
            {
                "success": True,
                "quote": response_serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class CouponValidateAPIView(APIView):
    """
    Optional coupon validate API.
    But CartQuoteAPIView already validates coupon and returns coupon_error.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CouponValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        coupon_code = serializer.validated_data["coupon_code"]
        subtotal = serializer.validated_data["subtotal"]

        coupon = get_coupon_by_code(coupon_code)

        try:
            validate_coupon(
                coupon=coupon,
                subtotal=subtotal,
                user=request.user,
            )
        except ValidationError as error:
            if hasattr(error, "messages"):
                message = error.messages[0]
            else:
                message = str(error)

            return Response(
                {
                    "success": False,
                    "valid": False,
                    "message": message,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "success": True,
                "valid": True,
                "message": "Coupon is valid.",
                "coupon": PublicCouponSerializer(
                    coupon,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class ActiveCouponListAPIView(ListAPIView):
    """
    Public available coupons.
    Only use this if frontend e available coupon list show korte chan.
    """

    serializer_class = PublicCouponSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_active_coupons()


class ActiveCampaignListAPIView(ListAPIView):
    """
    Public active campaigns.
    Sale campaign/offers frontend e show korte useful.
    """

    serializer_class = PublicCampaignSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return get_active_campaigns()


class PricingBootstrapAPIView(APIView):
    """
    Frontend er jonno combined endpoint.
    Available coupons + active campaigns ek sathe return korbe.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        coupons = get_active_coupons()
        campaigns = get_active_campaigns()

        return Response(
            {
                "coupons": PublicCouponSerializer(
                    coupons,
                    many=True,
                    context={"request": request},
                ).data,
                "campaigns": PublicCampaignSerializer(
                    campaigns,
                    many=True,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class CouponAdminListAPIView(ListAPIView):
    serializer_class = CouponSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return (
            Coupon.objects.prefetch_related(
                "products",
                "categories",
                "collections",
            )
            .all()
            .order_by("code")
        )


class CampaignAdminListAPIView(ListAPIView):
    serializer_class = CampaignSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return (
            Campaign.objects.prefetch_related(
                "products",
                "categories",
                "collections",
            )
            .all()
            .order_by("-priority", "-created_at")
        )


class CouponRedemptionAdminListAPIView(ListAPIView):
    serializer_class = CouponRedemptionSerializer
    permission_classes = [IsAdminUser]

    search_fields = [
        "coupon__code",
        "user__email",
        "order_reference",
    ]
    ordering_fields = [
        "created_at",
        "discount_amount",
    ]
    ordering = ["-created_at"]

    def get_queryset(self):
        return (
            CouponRedemption.objects.select_related(
                "coupon",
                "user",
            )
            .all()
            .order_by("-created_at")
        )