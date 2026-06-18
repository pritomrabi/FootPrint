from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .services import (
    add_to_wishlist,
    clear_wishlist,
    get_wishlist_items,
    remove_from_wishlist,
    toggle_wishlist,
)


def get_next_url(request):
    return request.POST.get("next") or request.GET.get("next") or "wishlist:wishlist_detail"


def wishlist_detail_view(request):
    items = get_wishlist_items(request)

    context = {
        "wishlist_items": items,
        "page_title": "Your Wishlist",
    }

    if not items:
        return render(request, "wishlist/wishlist_empty.html", context)

    return render(request, "wishlist/wishlist_detail.html", context)


def add_to_wishlist_view(request, product_id, variant_id=None):
    """
    POST preferred.
    GET fallback allowed for development/simple HTML testing.
    """
    try:
        add_to_wishlist(
            request=request,
            product_id=product_id,
            variant_id=variant_id,
        )
        messages.success(request, "Product added to wishlist.")

    except ValidationError as error:
        messages.error(
            request,
            error.messages[0] if hasattr(error, "messages") else str(error),
        )

    return redirect(get_next_url(request))


def remove_from_wishlist_view(request, product_id, variant_id=None):
    """
    POST preferred.
    GET fallback allowed for development/simple HTML testing.
    """
    remove_from_wishlist(
        request=request,
        product_id=product_id,
        variant_id=variant_id,
    )
    messages.success(request, "Product removed from wishlist.")

    return redirect(get_next_url(request))


def toggle_wishlist_view(request, product_id, variant_id=None):
    """
    POST preferred.
    GET fallback allowed for development/simple HTML testing.
    """
    try:
        result = toggle_wishlist(
            request=request,
            product_id=product_id,
            variant_id=variant_id,
        )

        if result.get("added"):
            messages.success(request, "Product added to wishlist.")
        else:
            messages.success(request, "Product removed from wishlist.")

    except ValidationError as error:
        messages.error(
            request,
            error.messages[0] if hasattr(error, "messages") else str(error),
        )

    return redirect(get_next_url(request))


@require_POST
def clear_wishlist_view(request):
    clear_wishlist(request)
    messages.success(request, "Wishlist cleared successfully.")

    return redirect("wishlist:wishlist_detail")