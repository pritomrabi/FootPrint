from django.db.models import Avg, Count

from orders.models import Order, OrderItem

from .models import ProductReview


def get_approved_reviews_for_product(product, limit=None):
    queryset = (
        ProductReview.objects.select_related(
            "user",
            "product",
            "variant",
            "order",
            "order_item",
        )
        .prefetch_related("images")
        .filter(
            product=product,
            status=ProductReview.Status.APPROVED,
        )
        .order_by("-is_featured", "-approved_at", "-created_at")
    )

    if limit:
        return queryset[:limit]

    return queryset


def get_review_summary_for_product(product):
    approved_reviews = ProductReview.objects.filter(
        product=product,
        status=ProductReview.Status.APPROVED,
    )

    summary = approved_reviews.aggregate(
        average_rating=Avg("rating"),
        review_count=Count("id"),
    )

    rating_breakdown = {}

    for rating in range(1, 6):
        rating_breakdown[rating] = approved_reviews.filter(rating=rating).count()

    average_rating = summary.get("average_rating") or 0
    review_count = summary.get("review_count") or 0

    return {
        "average_rating": round(float(average_rating), 1) if average_rating else 0,
        "review_count": review_count,
        "rating_breakdown": rating_breakdown,
    }


def get_pending_reviews(limit=50):
    return (
        ProductReview.objects.select_related(
            "product",
            "variant",
            "order",
            "user",
        )
        .filter(status=ProductReview.Status.PENDING)
        .order_by("-created_at")[:limit]
    )


def get_reviews_for_user(user):
    if user is None or not getattr(user, "is_authenticated", False):
        return ProductReview.objects.none()

    return (
        ProductReview.objects.select_related(
            "product",
            "variant",
            "order",
            "order_item",
        )
        .prefetch_related("images")
        .filter(user=user)
        .order_by("-created_at")
    )


def get_reviewable_order_items(user, product=None):
    if user is None or not getattr(user, "is_authenticated", False):
        return OrderItem.objects.none()

    queryset = (
        OrderItem.objects.select_related(
            "order",
            "product",
            "variant",
        )
        .filter(
            order__user=user,
            order__status=Order.Status.DELIVERED,
        )
        .exclude(
            reviews__isnull=False,
        )
        .order_by("-order__created_at")
    )

    if product is not None:
        queryset = queryset.filter(product=product)

    return queryset


def user_can_review_product(user, product):
    return get_reviewable_order_items(user=user, product=product).exists()