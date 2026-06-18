from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

from catalog.models import ProductVariant

from .selectors import get_pricing_dashboard_context
from .services import calculate_cart_quote


@staff_member_required
def pricing_overview_view(request):
    context = get_pricing_dashboard_context()
    context["page_title"] = "Pricing Overview"

    return render(request, "pricing/pricing_overview.html", context)


@staff_member_required
def quote_test_view(request):
    quote = None

    if request.method == "POST":
        variant_id = request.POST.get("variant_id")
        quantity = request.POST.get("quantity", 1)
        coupon_code = request.POST.get("coupon_code", "").strip()
        delivery_fee = request.POST.get("delivery_fee", "").strip()

        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            quantity = 1

        if quantity <= 0:
            quantity = 1

        if not variant_id:
            messages.error(request, "Variant ID is required.")
        else:
            cart_items = [
                {
                    "variant_id": variant_id,
                    "quantity": quantity,
                }
            ]

            quote = calculate_cart_quote(
                cart_items=cart_items,
                coupon_code=coupon_code,
                user=request.user,
                delivery_fee=delivery_fee if delivery_fee else None,
            )

            if quote["coupon_error"]:
                messages.error(request, quote["coupon_error"])
            else:
                messages.success(request, "Quote calculated successfully.")

    variants = (
        ProductVariant.objects.select_related(
            "product",
            "product__category",
        )
        .filter(is_active=True, product__is_active=True)
        .order_by("product__name", "sku")
    )

    context = {
        "page_title": "Quote Test",
        "quote": quote,
        "variants": variants,
    }

    return render(request, "pricing/quote_test.html", context)