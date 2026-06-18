from .services import (
    get_cart_count,
    get_cart_coupon_code,
    get_cart_items,
    get_cart_quote,
)


def get_cart_context(request):
    cart_items = get_cart_items(request)
    quote = get_cart_quote(request)
    cart_count = get_cart_count(request)

    return {
        "cart_items": cart_items,
        "quote": quote,
        "cart_count": cart_count,
        "coupon_code": get_cart_coupon_code(request),
    }