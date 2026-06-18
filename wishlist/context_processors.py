from .services import get_wishlist_items


def wishlist_summary(request):
    """
    Add this to settings.py TEMPLATES context_processors for navbar/header heart count.

    'wishlist.context_processors.wishlist_summary'
    """
    try:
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

        return {
            "wishlist_count": len(items),
            "wishlist_product_ids": wishlist_product_ids,
            "wishlist_variant_ids": wishlist_variant_ids,
        }

    except Exception:
        return {
            "wishlist_count": 0,
            "wishlist_product_ids": [],
            "wishlist_variant_ids": [],
        }