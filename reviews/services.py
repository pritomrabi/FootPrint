from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from orders.models import Order, OrderItem

from .models import ProductReview, ReviewImage


def clean_user(user):
    if user is not None and not getattr(user, "is_authenticated", False):
        return None
    return user


def validate_rating(rating):
    try:
        rating = int(rating)
    except (TypeError, ValueError):
        raise ValidationError("Rating must be a number between 1 and 5.")

    if rating < 1 or rating > 5:
        raise ValidationError("Rating must be between 1 and 5.")

    return rating


def get_reviewable_order_item_for_user(user, order_item_id):
    user = clean_user(user)

    if user is None:
        raise ValidationError("Please login to write a review.")

    order_item = (
        OrderItem.objects.select_related(
            "order",
            "product",
            "variant",
        )
        .filter(
            id=order_item_id,
            order__user=user,
        )
        .first()
    )

    if order_item is None:
        raise ValidationError("Reviewable order item not found.")

    if order_item.order.status != Order.Status.DELIVERED:
        raise ValidationError("You can review this product after delivery.")

    if ProductReview.objects.filter(order_item=order_item).exists():
        raise ValidationError("You have already reviewed this item.")

    return order_item


@transaction.atomic
def create_customer_review(
    user,
    order_item_id,
    rating,
    title,
    comment,
    images=None,
):
    user = clean_user(user)

    if user is None:
        raise ValidationError("Please login to write a review.")

    order_item = get_reviewable_order_item_for_user(
        user=user,
        order_item_id=order_item_id,
    )

    rating = validate_rating(rating)

    title = (title or "").strip()
    comment = (comment or "").strip()

    if not title:
        raise ValidationError("Review title is required.")

    if not comment:
        raise ValidationError("Review comment is required.")

    review = ProductReview.objects.create(
        user=user,
        product=order_item.product,
        variant=order_item.variant,
        order=order_item.order,
        order_item=order_item,
        rating=rating,
        title=title,
        comment=comment,
        customer_name=(
            getattr(user, "display_name", "")
            or getattr(user, "username", "")
            or getattr(user, "email", "")
        ),
        customer_email=getattr(user, "email", "") or "",
        status=ProductReview.Status.PENDING,
        source=ProductReview.Source.CUSTOMER,
        is_verified_purchase=True,
    )

    if images:
        for image in images:
            if image:
                ReviewImage.objects.create(
                    review=review,
                    image=image,
                    alt_text=review.title,
                )

    return review


@transaction.atomic
def approve_review(review, user=None):
    review.status = ProductReview.Status.APPROVED
    review.approved_at = timezone.now()
    review.save(update_fields=["status", "approved_at", "updated_at"])
    return review


@transaction.atomic
def reject_review(review, user=None, note=""):
    review.status = ProductReview.Status.REJECTED

    if note:
        review.admin_note = note

    review.save(update_fields=["status", "admin_note", "updated_at"])
    return review


@transaction.atomic
def mark_review_spam(review, user=None, note=""):
    review.status = ProductReview.Status.SPAM

    if note:
        review.admin_note = note

    review.save(update_fields=["status", "admin_note", "updated_at"])
    return review