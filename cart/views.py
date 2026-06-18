from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .selectors import get_cart_context
from .services import (
    add_to_cart,
    clear_cart,
    clear_cart_coupon,
    remove_from_cart,
    set_cart_coupon,
    update_cart_item,
)


def cart_detail_view(request):
    context = get_cart_context(request)

    quote = context.get("quote")

    if quote and quote.get("coupon_error"):
        messages.warning(request, quote["coupon_error"])

    if context["cart_count"] <= 0:
        return render(request, "cart/cart_empty.html", context)

    context["page_title"] = "Your Cart"

    return render(request, "cart/cart_detail.html", context)


def add_to_cart_view(request, variant_id):
    """
    POST preferred.
    GET fallback allowed for development/simple HTML linking.
    """
    quantity = (
        request.POST.get("quantity", 1)
        if request.method == "POST"
        else request.GET.get("quantity", 1)
    )

    try:
        add_to_cart(
            request=request,
            variant_id=variant_id,
            quantity=quantity,
        )
        messages.success(request, "Product added to cart.")

    except ValidationError as error:
        messages.error(
            request,
            error.messages[0] if hasattr(error, "messages") else str(error),
        )

    next_url = (
        request.POST.get("next")
        or request.GET.get("next")
        or "cart:cart_detail"
    )
    return redirect(next_url)


@require_POST
def update_cart_view(request, variant_id):
    quantity = request.POST.get("quantity", 1)

    try:
        update_cart_item(
            request=request,
            variant_id=variant_id,
            quantity=quantity,
        )
        messages.success(request, "Cart updated successfully.")

    except ValidationError as error:
        messages.error(
            request,
            error.messages[0] if hasattr(error, "messages") else str(error),
        )

    return redirect("cart:cart_detail")


@require_POST
def remove_from_cart_view(request, variant_id):
    remove_from_cart(request, variant_id)
    messages.success(request, "Item removed from cart.")

    return redirect("cart:cart_detail")


@require_POST
def clear_cart_view(request):
    clear_cart(request)
    messages.success(request, "Cart cleared successfully.")

    return redirect("cart:cart_detail")


@require_POST
def apply_coupon_view(request):
    coupon_code = request.POST.get("coupon_code", "").strip()

    if not coupon_code:
        messages.error(request, "Please enter a coupon code.")
        return redirect("cart:cart_detail")

    set_cart_coupon(request, coupon_code)
    messages.success(
        request,
        f"Coupon {coupon_code.upper()} applied. Quote will validate it.",
    )

    return redirect("cart:cart_detail")


@require_POST
def remove_coupon_view(request):
    clear_cart_coupon(request)
    messages.success(request, "Coupon removed.")

    return redirect("cart:cart_detail")