from django.core.exceptions import ValidationError

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    CartCouponSerializer,
    CartItemInputSerializer,
    CartItemUpdateSerializer,
    CartResponseSerializer,
)
from .services import (
    add_to_cart,
    clear_cart,
    clear_cart_coupon,
    get_cart_count,
    get_cart_coupon_code,
    get_cart_items,
    get_cart_quote,
    remove_from_cart,
    set_cart_coupon,
    update_cart_item,
)


def validation_error_message(error):
    if hasattr(error, "messages") and error.messages:
        return error.messages[0]

    return str(error)


def build_cart_response(request):
    cart_items = get_cart_items(request)
    quote = get_cart_quote(request)
    cart_count = get_cart_count(request)
    coupon_code = get_cart_coupon_code(request)

    data = {
        "cart_count": cart_count,
        "coupon_code": coupon_code,
        "items": cart_items,
        "quote": quote,
    }

    serializer = CartResponseSerializer(
        data,
        context={"request": request},
    )

    return serializer.data


class CartDetailAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "success": True,
                "cart": build_cart_response(request),
            },
            status=status.HTTP_200_OK,
        )


class CartAddAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CartItemInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            add_to_cart(
                request=request,
                variant_id=serializer.validated_data["variant_id"],
                quantity=serializer.validated_data["quantity"],
            )
        except ValidationError as error:
            return Response(
                {
                    "success": False,
                    "message": validation_error_message(error),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "success": True,
                "message": "Product added to cart.",
                "cart": build_cart_response(request),
            },
            status=status.HTTP_200_OK,
        )


class CartUpdateAPIView(APIView):
    permission_classes = [AllowAny]

    def patch(self, request, variant_id):
        serializer = CartItemUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            update_cart_item(
                request=request,
                variant_id=variant_id,
                quantity=serializer.validated_data["quantity"],
            )
        except ValidationError as error:
            return Response(
                {
                    "success": False,
                    "message": validation_error_message(error),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "success": True,
                "message": "Cart updated successfully.",
                "cart": build_cart_response(request),
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request, variant_id):
        return self.patch(request, variant_id)


class CartRemoveAPIView(APIView):
    permission_classes = [AllowAny]

    def delete(self, request, variant_id):
        remove_from_cart(request, variant_id)

        return Response(
            {
                "success": True,
                "message": "Item removed from cart.",
                "cart": build_cart_response(request),
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request, variant_id):
        remove_from_cart(request, variant_id)

        return Response(
            {
                "success": True,
                "message": "Item removed from cart.",
                "cart": build_cart_response(request),
            },
            status=status.HTTP_200_OK,
        )


class CartClearAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        clear_cart(request)

        return Response(
            {
                "success": True,
                "message": "Cart cleared successfully.",
                "cart": build_cart_response(request),
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request):
        return self.post(request)


class CartApplyCouponAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CartCouponSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        coupon_code = serializer.validated_data["coupon_code"].strip()

        set_cart_coupon(request, coupon_code)

        cart_data = build_cart_response(request)
        coupon_error = cart_data.get("quote", {}).get("coupon_error", "")

        if coupon_error:
            return Response(
                {
                    "success": False,
                    "message": coupon_error,
                    "cart": cart_data,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "success": True,
                "message": f"Coupon {coupon_code.upper()} applied.",
                "cart": cart_data,
            },
            status=status.HTTP_200_OK,
        )


class CartRemoveCouponAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        clear_cart_coupon(request)

        return Response(
            {
                "success": True,
                "message": "Coupon removed.",
                "cart": build_cart_response(request),
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request):
        return self.post(request)