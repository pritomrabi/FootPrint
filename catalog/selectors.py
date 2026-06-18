from django.db.models import Prefetch

from .models import Category, Product, ProductMedia, ProductVariant


def get_active_categories():
    return (
        Category.objects.filter(is_active=True)
        .select_related("parent")
        .order_by("sort_order", "name")
    )


def get_active_product_queryset():
    active_variants = ProductVariant.objects.filter(is_active=True).order_by(
        "sort_order",
        "id",
    )

    active_media = ProductMedia.objects.filter(is_active=True).order_by(
        "sort_order",
        "id",
    )

    return (
        Product.objects.filter(
            is_active=True,
            category__is_active=True,
        )
        .select_related("category")
        .prefetch_related(
            Prefetch("variants", queryset=active_variants),
            Prefetch("media", queryset=active_media),
            "attribute_values__attribute",
        )
    )


def get_featured_products(limit=8):
    return get_active_product_queryset().filter(is_featured=True).order_by("-created_at")[
        :limit
    ]


def get_new_arrivals(limit=8):
    return get_active_product_queryset().filter(is_new_arrival=True).order_by(
        "-created_at"
    )[:limit]


def get_best_sellers(limit=8):
    return get_active_product_queryset().filter(is_best_seller=True).order_by(
        "-created_at"
    )[:limit]


def get_product_by_slug(slug):
    return get_active_product_queryset().filter(slug=slug).first()


def get_related_products(product, limit=4):
    if product is None:
        return Product.objects.none()

    return (
        get_active_product_queryset()
        .filter(category=product.category)
        .exclude(pk=product.pk)
        .order_by("-is_featured", "-created_at")[:limit]
    )


def get_products_by_category(category_slug):
    category = Category.objects.filter(
        slug=category_slug,
        is_active=True,
    ).first()

    if category is None:
        return category, Product.objects.none()

    child_categories = Category.objects.filter(
        parent=category,
        is_active=True,
    ).values_list("id", flat=True)

    category_ids = [category.id, *child_categories]

    products = get_active_product_queryset().filter(category_id__in=category_ids)

    return category, products.order_by("-created_at")