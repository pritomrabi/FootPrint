from django.http import Http404
from django.shortcuts import render

from reviews.selectors import (
    get_approved_reviews_for_product,
    get_review_summary_for_product,
    get_reviewable_order_items,
)

from .selectors import (
    get_active_categories,
    get_best_sellers,
    get_featured_products,
    get_new_arrivals,
    get_product_by_slug,
    get_products_by_category,
    get_related_products,
)


def product_list_view(request):
    products = get_featured_products(limit=12)

    if not products:
        products = get_new_arrivals(limit=12)

    context = {
        "categories": get_active_categories(),
        "products": products,
        "featured_products": get_featured_products(limit=4),
        "new_arrivals": get_new_arrivals(limit=4),
        "best_sellers": get_best_sellers(limit=4),
        "page_title": "Shop Premium Footwear",
    }

    return render(request, "catalog/product_list.html", context)


def product_detail_view(request, slug):
    product = get_product_by_slug(slug)

    if product is None:
        raise Http404("Product not found")

    variants = product.variants.filter(is_active=True).order_by("sort_order", "id")
    media_items = product.media.filter(is_active=True).order_by("sort_order", "id")
    related_products = get_related_products(product, limit=4)

    reviews = get_approved_reviews_for_product(product)
    review_summary = get_review_summary_for_product(product)

    if request.user.is_authenticated:
        reviewable_items = get_reviewable_order_items(
            user=request.user,
            product=product,
        )
    else:
        reviewable_items = []

    context = {
        "product": product,
        "variants": variants,
        "media_items": media_items,
        "related_products": related_products,
        "default_variant": product.default_variant,
        "reviews": reviews,
        "review_summary": review_summary,
        "reviewable_items": reviewable_items,
        "page_title": product.meta_title or product.name,
        "meta_description": product.meta_description or product.short_description,
    }

    return render(request, "catalog/product_detail.html", context)


def category_detail_view(request, slug):
    category, products = get_products_by_category(slug)

    if category is None:
        raise Http404("Category not found")

    context = {
        "category": category,
        "categories": get_active_categories(),
        "products": products,
        "page_title": category.name,
    }

    return render(request, "catalog/category_detail.html", context)