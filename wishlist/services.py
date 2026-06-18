from django.core.exceptions import ValidationError
from django.db.models import Count

from catalog.models import Product, ProductVariant

from .models import Wishlist, WishlistItem


WISHLIST_SESSION_KEY = "buniadi_wishlist"


def get_wishlist_session(request):
    wishlist = request.session.get(WISHLIST_SESSION_KEY)

    if not isinstance(wishlist, dict):
        wishlist = {}

    if "items" not in wishlist or not isinstance(wishlist.get("items"), dict):
        wishlist["items"] = {}

    request.session[WISHLIST_SESSION_KEY] = wishlist
    request.session.modified = True

    return wishlist


def save_wishlist_session(request, wishlist):
    request.session[WISHLIST_SESSION_KEY] = wishlist
    request.session.modified = True
    return wishlist


def get_or_create_user_wishlist(user):
    if user is None or not getattr(user, "is_authenticated", False):
        raise ValidationError("Authenticated user is required.")

    wishlist, _ = Wishlist.objects.get_or_create(user=user)
    return wishlist


def make_session_key(product_id, variant_id=None):
    if variant_id:
        return f"{product_id}:{variant_id}"
    return str(product_id)


def get_active_product(product_id):
    return Product.objects.filter(
        pk=product_id,
        is_active=True,
        category__is_active=True,
    ).first()


def get_active_variant(product, variant_id=None):
    if not variant_id:
        return None

    return ProductVariant.objects.filter(
        pk=variant_id,
        product=product,
        is_active=True,
        product__is_active=True,
        product__category__is_active=True,
    ).first()


def add_to_wishlist(request, product_id, variant_id=None):
    product = get_active_product(product_id)

    if product is None:
        raise ValidationError("Product not found or inactive.")

    variant = get_active_variant(product, variant_id)

    if variant_id and variant is None:
        raise ValidationError("Product variant not found or inactive.")

    if request.user.is_authenticated:
        wishlist = get_or_create_user_wishlist(request.user)

        WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product,
            variant=variant,
        )

        return {
            "status": "added",
            "product": product,
            "variant": variant,
        }

    wishlist = get_wishlist_session(request)
    items = wishlist["items"]

    key = make_session_key(product.id, variant.id if variant else None)

    items[key] = {
        "product_id": product.id,
        "variant_id": variant.id if variant else None,
    }

    save_wishlist_session(request, wishlist)

    return {
        "status": "added",
        "product": product,
        "variant": variant,
    }


def remove_from_wishlist(request, product_id, variant_id=None):
    if request.user.is_authenticated:
        wishlist = get_or_create_user_wishlist(request.user)

        WishlistItem.objects.filter(
            wishlist=wishlist,
            product_id=product_id,
            variant_id=variant_id,
        ).delete()

        return {
            "status": "removed",
            "product_id": product_id,
            "variant_id": variant_id,
        }

    wishlist = get_wishlist_session(request)
    items = wishlist["items"]

    key = make_session_key(product_id, variant_id)

    items.pop(key, None)

    save_wishlist_session(request, wishlist)

    return {
        "status": "removed",
        "product_id": product_id,
        "variant_id": variant_id,
    }


def is_in_wishlist(request, product_id, variant_id=None):
    if request.user.is_authenticated:
        wishlist = Wishlist.objects.filter(user=request.user).first()

        if wishlist is None:
            return False

        return WishlistItem.objects.filter(
            wishlist=wishlist,
            product_id=product_id,
            variant_id=variant_id,
        ).exists()

    wishlist = get_wishlist_session(request)
    key = make_session_key(product_id, variant_id)

    return key in wishlist.get("items", {})


def toggle_wishlist(request, product_id, variant_id=None):
    if is_in_wishlist(request, product_id, variant_id):
        remove_from_wishlist(request, product_id, variant_id)

        return {
            "status": "removed",
            "added": False,
            "removed": True,
        }

    add_to_wishlist(request, product_id, variant_id)

    return {
        "status": "added",
        "added": True,
        "removed": False,
    }


def clear_wishlist(request):
    if request.user.is_authenticated:
        wishlist = Wishlist.objects.filter(user=request.user).first()

        if wishlist:
            wishlist.items.all().delete()

        return {
            "status": "cleared",
        }

    wishlist = {
        "items": {},
    }

    save_wishlist_session(request, wishlist)

    return {
        "status": "cleared",
    }


def get_wishlist_items(request):
    if request.user.is_authenticated:
        wishlist = Wishlist.objects.filter(user=request.user).first()

        if wishlist is None:
            return []

        return list(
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

    wishlist = get_wishlist_session(request)
    items = wishlist.get("items", {})

    cleaned_items = {}
    wishlist_items = []

    product_ids = []
    variant_ids = []

    for key, item in items.items():
        product_id = item.get("product_id")
        variant_id = item.get("variant_id")

        if product_id:
            product_ids.append(product_id)

        if variant_id:
            variant_ids.append(variant_id)

    products = (
        Product.objects.filter(
            id__in=product_ids,
            is_active=True,
            category__is_active=True,
        )
        .select_related("category")
        .prefetch_related("media", "variants")
    )
    product_map = {product.id: product for product in products}

    variants = ProductVariant.objects.filter(
        id__in=variant_ids,
        is_active=True,
        product__is_active=True,
        product__category__is_active=True,
    ).select_related("product")

    variant_map = {variant.id: variant for variant in variants}

    for key, item in items.items():
        product_id = item.get("product_id")
        variant_id = item.get("variant_id")

        product = product_map.get(product_id)

        if product is None:
            continue

        variant = None

        if variant_id:
            variant = variant_map.get(variant_id)

            if variant is None:
                continue

        clean_key = make_session_key(product.id, variant.id if variant else None)

        cleaned_items[clean_key] = {
            "product_id": product.id,
            "variant_id": variant.id if variant else None,
        }

        wishlist_items.append(
            {
                "product": product,
                "variant": variant,
                "product_id": product.id,
                "variant_id": variant.id if variant else None,
            }
        )

    if cleaned_items != items:
        wishlist["items"] = cleaned_items
        save_wishlist_session(request, wishlist)

    return wishlist_items


def get_wishlist_count(request):
    if request.user.is_authenticated:
        wishlist = Wishlist.objects.filter(user=request.user).first()

        if wishlist is None:
            return 0

        return WishlistItem.objects.filter(
            wishlist=wishlist,
            product__is_active=True,
            product__category__is_active=True,
        ).count()

    wishlist = get_wishlist_session(request)
    return len(wishlist.get("items", {}))


def sync_session_wishlist_to_user(request, user=None):
    if user is None:
        user = request.user

    if user is None or not getattr(user, "is_authenticated", False):
        return {
            "synced": 0,
            "skipped": 0,
        }

    session_wishlist = get_wishlist_session(request)
    items = session_wishlist.get("items", {})

    wishlist = get_or_create_user_wishlist(user)

    synced = 0
    skipped = 0

    for key, item in items.items():
        product_id = item.get("product_id")
        variant_id = item.get("variant_id")

        product = get_active_product(product_id)

        if product is None:
            skipped += 1
            continue

        variant = get_active_variant(product, variant_id)

        if variant_id and variant is None:
            skipped += 1
            continue

        _, created = WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product,
            variant=variant,
        )

        if created:
            synced += 1
        else:
            skipped += 1

    session_wishlist["items"] = {}
    save_wishlist_session(request, session_wishlist)

    return {
        "synced": synced,
        "skipped": skipped,
    }


def get_most_wishlisted_products(limit=10):
    return (
        Product.objects.filter(
            is_active=True,
            category__is_active=True,
        )
        .annotate(wishlist_count=Count("wishlist_items"))
        .filter(wishlist_count__gt=0)
        .order_by("-wishlist_count", "-created_at")[:limit]
    )