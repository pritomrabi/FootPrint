from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Product
from orders.models import OrderItem

from .forms import ProductReviewForm
from .selectors import get_reviews_for_user, get_reviewable_order_items
from .services import create_customer_review


@login_required
def my_reviews_view(request):
    reviews = get_reviews_for_user(request.user)

    context = {
        "page_title": "My Reviews",
        "reviews": reviews,
    }

    return render(request, "reviews/my_reviews.html", context)


@login_required
def product_review_form_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    reviewable_items = get_reviewable_order_items(request.user, product=product)

    if not reviewable_items.exists():
        messages.warning(
            request,
            "You can review this product after your delivered order.",
        )
        return redirect("catalog:product_detail", slug=product.slug)

    form = ProductReviewForm()

    context = {
        "page_title": f"Review {product.name}",
        "product": product,
        "reviewable_items": reviewable_items,
        "form": form,
    }

    return render(request, "reviews/review_form.html", context)


@login_required
@require_POST
def submit_product_review_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    form = ProductReviewForm(request.POST, request.FILES)

    if not form.is_valid():
        messages.error(request, "Please correct the review form.")
        return redirect("reviews:product_review_form", slug=product.slug)

    order_item_id = request.POST.get("order_item_id")

    if not order_item_id:
        first_item = get_reviewable_order_items(request.user, product=product).first()

        if first_item is None:
            messages.error(request, "No delivered order item found for review.")
            return redirect("catalog:product_detail", slug=product.slug)

        order_item_id = first_item.id

    try:
        create_customer_review(
            user=request.user,
            order_item_id=order_item_id,
            rating=form.cleaned_data["rating"],
            title=form.cleaned_data["title"],
            comment=form.cleaned_data["comment"],
            images=request.FILES.getlist("images"),
        )
        messages.success(
            request,
            "Your review has been submitted and is waiting for approval.",
        )

    except ValidationError as error:
        messages.error(
            request,
            error.messages[0] if hasattr(error, "messages") else str(error),
        )

    return redirect("catalog:product_detail", slug=product.slug)


@login_required
def order_item_review_form_view(request, order_item_id):
    order_item = get_object_or_404(
        OrderItem.objects.select_related("order", "product", "variant"),
        id=order_item_id,
        order__user=request.user,
    )

    product = order_item.product
    form = ProductReviewForm()

    context = {
        "page_title": f"Review {product.name}",
        "product": product,
        "order_item": order_item,
        "form": form,
    }

    return render(request, "reviews/review_form.html", context)


@login_required
@require_POST
def submit_order_item_review_view(request, order_item_id):
    order_item = get_object_or_404(
        OrderItem.objects.select_related("order", "product", "variant"),
        id=order_item_id,
        order__user=request.user,
    )

    form = ProductReviewForm(request.POST, request.FILES)

    if not form.is_valid():
        messages.error(request, "Please correct the review form.")
        return redirect("reviews:order_item_review_form", order_item_id=order_item.id)

    try:
        create_customer_review(
            user=request.user,
            order_item_id=order_item.id,
            rating=form.cleaned_data["rating"],
            title=form.cleaned_data["title"],
            comment=form.cleaned_data["comment"],
            images=request.FILES.getlist("images"),
        )
        messages.success(
            request,
            "Your review has been submitted and is waiting for approval.",
        )

    except ValidationError as error:
        messages.error(
            request,
            error.messages[0] if hasattr(error, "messages") else str(error),
        )

    return redirect("reviews:my_reviews")