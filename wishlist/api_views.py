from django.core.exceptions import ValidationError

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    WishlistInputSerializer,
    WishlistResponseSerializer,
)
from .services import (
    add_to_wishlist,
    clear_wishlist,
    get_wishlist_items,
    remove_from_wishlist,
    toggle_wishlist,
    get_wishlist_count,
    is_in_wishlist,
    sync_session_wishlist_to_user,
)


def validation_error_message(error):
    if hasattr(error, "messages") and error.messages:
        return error.messages[0]

    return str(error)


def build_wishlist_response(request):
    items = get_wishlist_items(request)

    wishlist_product_ids = []
    wishlist_variant_ids = []

    for item in items:
        if isinstance(item, dict):
            product_id = item.get("product_id")
            variant_id = item.get("variant_id")
        else:
            product_id = item.product_id
            variant_id = item.variant_id

        if product_id:
            wishlist_product_ids.append(product_id)

        if variant_id:
            wishlist_variant_ids.append(variant_id)

    data = {
        "wishlist_count": len(items),
        "wishlist_product_ids": wishlist_product_ids,
        "wishlist_variant_ids": wishlist_variant_ids,
        "items": items,
    }

    serializer = WishlistResponseSerializer(
        data,
        context={"request": request},
    )

    return serializer.data


class WishlistDetailAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "success": True,
                "wishlist": build_wishlist_response(request),
            },
            status=status.HTTP_200_OK,
        )


class WishlistAddAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = WishlistInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data["product_id"]
        variant_id = serializer.validated_data.get("variant_id")

        try:
            add_to_wishlist(
                request=request,
                product_id=product_id,
                variant_id=variant_id,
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
                "message": "Product added to wishlist.",
                "wishlist": build_wishlist_response(request),
            },
            status=status.HTTP_200_OK,
        )


class WishlistRemoveAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = WishlistInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data["product_id"]
        variant_id = serializer.validated_data.get("variant_id")

        remove_from_wishlist(
            request=request,
            product_id=product_id,
            variant_id=variant_id,
        )

        return Response(
            {
                "success": True,
                "message": "Product removed from wishlist.",
                "wishlist": build_wishlist_response(request),
            },
            status=status.HTTP_200_OK,
        )


class WishlistToggleAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = WishlistInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data["product_id"]
        variant_id = serializer.validated_data.get("variant_id")

        try:
            result = toggle_wishlist(
                request=request,
                product_id=product_id,
                variant_id=variant_id,
            )
        except ValidationError as error:
            return Response(
                {
                    "success": False,
                    "message": validation_error_message(error),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        message = "Product added to wishlist." if result.get("added") else "Product removed from wishlist."

        return Response(
            {
                "success": True,
                "message": message,
                "status": result.get("status"),
                "added": result.get("added"),
                "removed": result.get("removed"),
                "wishlist": build_wishlist_response(request),
            },
            status=status.HTTP_200_OK,
        )


class WishlistClearAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        clear_wishlist(request)

        return Response(
            {
                "success": True,
                "message": "Wishlist cleared successfully.",
                "wishlist": build_wishlist_response(request),
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request):
        return self.post(request)


class WishlistCheckAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        product_id = request.query_params.get("product_id")
        variant_id = request.query_params.get("variant_id")

        if not product_id:
            return Response(
                {
                    "success": False,
                    "message": "product_id is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            product_id = int(product_id)
        except (TypeError, ValueError):
            return Response(
                {
                    "success": False,
                    "message": "product_id must be a valid integer.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if variant_id:
            try:
                variant_id = int(variant_id)
            except (TypeError, ValueError):
                return Response(
                    {
                        "success": False,
                        "message": "variant_id must be a valid integer.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            variant_id = None

        return Response(
            {
                "success": True,
                "in_wishlist": is_in_wishlist(
                    request=request,
                    product_id=product_id,
                    variant_id=variant_id,
                ),
            },
            status=status.HTTP_200_OK,
        )


class WishlistSummaryAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        wishlist = build_wishlist_response(request)

        return Response(
            {
                "success": True,
                "wishlist_count": wishlist["wishlist_count"],
                "wishlist_product_ids": wishlist["wishlist_product_ids"],
                "wishlist_variant_ids": wishlist["wishlist_variant_ids"],
            },
            status=status.HTTP_200_OK,
        )


class WishlistSyncAPIView(APIView):
    """
    Login er por frontend chaile call korte parbe.
    Guest session wishlist logged-in user wishlist e merge hobe.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        if not request.user.is_authenticated:
            return Response(
                {
                    "success": False,
                    "message": "Login required to sync wishlist.",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        result = sync_session_wishlist_to_user(request)

        return Response(
            {
                "success": True,
                "message": "Wishlist synced successfully.",
                "synced": result.get("synced", 0),
                "skipped": result.get("skipped", 0),
                "wishlist": build_wishlist_response(request),
            },
            status=status.HTTP_200_OK,
        )