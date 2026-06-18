from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Product
from .models import ProductReview
from .selectors import (
    get_approved_reviews_for_product,
    get_pending_reviews,
    get_review_summary_for_product,
    get_reviewable_order_items,
    get_reviews_for_user,
    user_can_review_product,
)
from .serializers import (
    ProductReviewSerializer,
    PublicProductReviewSerializer,
    ReviewCreateSerializer,
    ReviewStatusUpdateSerializer,
    ReviewSummarySerializer,
    ReviewableOrderItemSerializer,
)
from .services import (
    approve_review,
    create_customer_review,
    mark_review_spam,
    reject_review,
)


def validation_error_message(error):
    if hasattr(error, "messages") and error.messages:
        return error.messages[0]

    return str(error)


class ProductReviewListAPIView(APIView):
    """
    Public product reviews.

    GET /api/reviews/product/<slug>/
    """

    permission_classes = [AllowAny]

    def get(self, request, slug):
        product = get_object_or_404(Product, slug=slug, is_active=True)

        reviews = get_approved_reviews_for_product(product)
        summary = get_review_summary_for_product(product)

        return Response(
            {
                "success": True,
                "product": {
                    "id": product.id,
                    "name": product.name,
                    "slug": product.slug,
                },
                "summary": ReviewSummarySerializer(summary).data,
                "reviews": PublicProductReviewSerializer(
                    reviews,
                    many=True,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class ProductReviewSummaryAPIView(APIView):
    """
    Public product review summary only.

    GET /api/reviews/product/<slug>/summary/
    """

    permission_classes = [AllowAny]

    def get(self, request, slug):
        product = get_object_or_404(Product, slug=slug, is_active=True)
        summary = get_review_summary_for_product(product)

        return Response(
            {
                "success": True,
                "summary": ReviewSummarySerializer(summary).data,
            },
            status=status.HTTP_200_OK,
        )


class MyReviewListAPIView(ListAPIView):
    """
    Logged-in user's submitted reviews.

    GET /api/reviews/my/
    """

    serializer_class = ProductReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_reviews_for_user(self.request.user)


class MyReviewableOrderItemListAPIView(ListAPIView):
    """
    Delivered order items that user can review.

    GET /api/reviews/reviewable-items/
    GET /api/reviews/reviewable-items/?product=product-slug
    """

    serializer_class = ReviewableOrderItemSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        product_slug = self.request.query_params.get("product", "").strip()
        product = None

        if product_slug:
            product = Product.objects.filter(
                slug=product_slug,
                is_active=True,
            ).first()

            if product is None:
                return []

        return get_reviewable_order_items(
            user=self.request.user,
            product=product,
        )


class CanReviewProductAPIView(APIView):
    """
    Check if logged-in user can review product.

    GET /api/reviews/product/<slug>/can-review/
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, slug):
        product = get_object_or_404(Product, slug=slug, is_active=True)

        return Response(
            {
                "success": True,
                "can_review": user_can_review_product(
                    user=request.user,
                    product=product,
                ),
            },
            status=status.HTTP_200_OK,
        )


class SubmitProductReviewAPIView(APIView):
    """
    Submit review by product slug.

    POST /api/reviews/product/<slug>/submit/

    multipart/form-data or JSON:
    {
        "order_item_id": 1, optional
        "rating": 5,
        "title": "Beautiful quality",
        "comment": "Very premium product"
    }

    images field optional for multipart.
    """

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request, slug):
        product = get_object_or_404(Product, slug=slug, is_active=True)

        serializer = ReviewCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order_item_id = serializer.validated_data.get("order_item_id")

        if not order_item_id:
            first_item = get_reviewable_order_items(
                request.user,
                product=product,
            ).first()

            if first_item is None:
                return Response(
                    {
                        "success": False,
                        "message": "No delivered order item found for review.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            order_item_id = first_item.id

        images = request.FILES.getlist("images")

        try:
            review = create_customer_review(
                user=request.user,
                order_item_id=order_item_id,
                rating=serializer.validated_data["rating"],
                title=serializer.validated_data["title"],
                comment=serializer.validated_data["comment"],
                images=images,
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
                "message": "Your review has been submitted and is waiting for approval.",
                "review": ProductReviewSerializer(
                    review,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_201_CREATED,
        )


class SubmitOrderItemReviewAPIView(APIView):
    """
    Submit review by order item id.

    POST /api/reviews/order-item/<order_item_id>/submit/
    """

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request, order_item_id):
        serializer = ReviewCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        images = request.FILES.getlist("images")

        try:
            review = create_customer_review(
                user=request.user,
                order_item_id=order_item_id,
                rating=serializer.validated_data["rating"],
                title=serializer.validated_data["title"],
                comment=serializer.validated_data["comment"],
                images=images,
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
                "message": "Your review has been submitted and is waiting for approval.",
                "review": ProductReviewSerializer(
                    review,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_201_CREATED,
        )


class AdminReviewListAPIView(ListAPIView):
    serializer_class = ProductReviewSerializer
    permission_classes = [IsAdminUser]

    search_fields = [
        "title",
        "comment",
        "customer_name",
        "customer_email",
        "product__name",
        "order__order_number",
    ]
    ordering_fields = [
        "created_at",
        "approved_at",
        "rating",
        "status",
    ]
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = (
            ProductReview.objects.select_related(
                "user",
                "product",
                "variant",
                "order",
                "order_item",
            )
            .prefetch_related("images")
            .all()
            .order_by("-created_at")
        )

        review_status = self.request.query_params.get("status", "").strip()
        rating = self.request.query_params.get("rating", "").strip()
        search = self.request.query_params.get("search", "").strip()

        if review_status:
            queryset = queryset.filter(status=review_status)

        if rating:
            queryset = queryset.filter(rating=rating)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(comment__icontains=search)
                | Q(customer_name__icontains=search)
                | Q(customer_email__icontains=search)
                | Q(product__name__icontains=search)
                | Q(order__order_number__icontains=search)
            )

        return queryset


class AdminPendingReviewListAPIView(ListAPIView):
    serializer_class = ProductReviewSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return get_pending_reviews(limit=100)


class AdminReviewDetailAPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        review = (
            ProductReview.objects.select_related(
                "user",
                "product",
                "variant",
                "order",
                "order_item",
            )
            .prefetch_related("images")
            .filter(pk=pk)
            .first()
        )

        if review is None:
            return Response(
                {
                    "success": False,
                    "message": "Review not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "success": True,
                "review": ProductReviewSerializer(
                    review,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class AdminReviewStatusUpdateAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        review = ProductReview.objects.filter(pk=pk).first()

        if review is None:
            return Response(
                {
                    "success": False,
                    "message": "Review not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ReviewStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data["status"]
        note = serializer.validated_data.get("note", "")

        if new_status == ProductReview.Status.APPROVED:
            review = approve_review(review, user=request.user)

        elif new_status == ProductReview.Status.REJECTED:
            review = reject_review(review, user=request.user, note=note)

        elif new_status == ProductReview.Status.SPAM:
            review = mark_review_spam(review, user=request.user, note=note)

        return Response(
            {
                "success": True,
                "message": "Review status updated successfully.",
                "review": ProductReviewSerializer(
                    review,
                    context={"request": request},
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class ReviewChoicesAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "statuses": [
                    {
                        "value": value,
                        "label": label,
                    }
                    for value, label in ProductReview.Status.choices
                ],
                "sources": [
                    {
                        "value": value,
                        "label": label,
                    }
                    for value, label in ProductReview.Source.choices
                ],
                "ratings": [
                    {
                        "value": 5,
                        "label": "5 - Excellent",
                    },
                    {
                        "value": 4,
                        "label": "4 - Very good",
                    },
                    {
                        "value": 3,
                        "label": "3 - Good",
                    },
                    {
                        "value": 2,
                        "label": "2 - Fair",
                    },
                    {
                        "value": 1,
                        "label": "1 - Poor",
                    },
                ],
            },
            status=status.HTTP_200_OK,
        )