from .services import get_cart_count, get_cart_coupon_code, get_cart_quote


def cart_summary(request):
    """
    Use this in global templates/header mini cart.

    settings.py TEMPLATES context_processors e add korte hobe:

    'cart.context_processors.cart_summary'
    """
    try:
        cart_count = get_cart_count(request)

        cart_total = 0

        if cart_count > 0:
            quote = get_cart_quote(request)
            cart_total = quote.get("total", 0)

        return {
            "cart_count": cart_count,
            "cart_total": cart_total,
            "cart_coupon_code": get_cart_coupon_code(request),
        }

    except Exception:
        return {
            "cart_count": 0,
            "cart_total": 0,
            "cart_coupon_code": "",
        }