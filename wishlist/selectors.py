from django.db.models import Count

from catalog.models import Product

from .models import Wishlist, WishlistItem


def get_user_wishlist(user):
    if user is None or not getattr(user, "is_authenticated", False):
        return None

    return Wishlist.objects.filter(user=user).first()


def get_user_wishlist_items(user):
    wishlist = get_user_wishlist(user)

    if wishlist is None:
        return WishlistItem.objects.none()

    return (
        WishlistItem.objects.filter(
            wishlist=wishlist,
            product__is_active=True,
            product__category__is_active=True,
        )
        .select_related(
            "wishlist",
            "product",
            "product__category",
            "variant",
        )
        .order_by("-created_at")
    )


def get_wishlist_products_for_user(user):
    return Product.objects.filter(
        wishlist_items__wishlist__user=user,
        is_active=True,
        category__is_active=True,
    ).select_related("category").distinct()


def get_most_wishlisted_products(limit=10):
    return (
        Product.objects.filter(
            is_active=True,
            category__is_active=True,
        )
        .annotate(wishlist_count=Count("wishlist_items"))
        .filter(wishlist_count__gt=0)
        .select_related("category")
        .order_by("-wishlist_count", "-created_at")[:limit]
    )