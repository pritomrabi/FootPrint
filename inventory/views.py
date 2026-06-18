from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import redirect, render

from .models import InventoryStock
from .selectors import get_all_stock_items, get_stock_movements
from .services import adjust_stock


def staff_required(user):
    return user.is_authenticated and user.is_staff


@login_required
@user_passes_test(staff_required)
def stock_list_view(request):
    stock_items = get_all_stock_items()

    context = {
        "stock_items": stock_items,
        "page_title": "Inventory Stock",
    }

    return render(request, "inventory/stock_list.html", context)


@login_required
@user_passes_test(staff_required)
def stock_detail_view(request, pk):
    stock = (
        InventoryStock.objects.select_related(
            "variant",
            "variant__product",
            "variant__product__category",
        )
        .filter(pk=pk)
        .first()
    )

    if stock is None:
        raise Http404("Stock item not found")

    movements = get_stock_movements(stock=stock, limit=100)

    context = {
        "stock": stock,
        "movements": movements,
        "page_title": f"Stock Detail - {stock.variant.sku}",
    }

    return render(request, "inventory/stock_detail.html", context)


@login_required
@user_passes_test(staff_required)
def stock_adjust_view(request, pk):
    stock = (
        InventoryStock.objects.select_related(
            "variant",
            "variant__product",
        )
        .filter(pk=pk)
        .first()
    )

    if stock is None:
        raise Http404("Stock item not found")

    if request.method == "POST":
        new_available_quantity = request.POST.get("available_quantity")
        reason = request.POST.get("reason", "").strip()

        try:
            updated_stock = adjust_stock(
                variant=stock.variant,
                new_available_quantity=new_available_quantity,
                user=request.user,
                reason=reason or "Manual stock adjustment from backend.",
            )

            messages.success(
                request,
                f"Stock updated successfully for SKU {updated_stock.variant.sku}.",
            )

            return redirect("inventory:stock_detail", pk=updated_stock.pk)

        except ValidationError as error:
            messages.error(request, error.messages[0] if hasattr(error, "messages") else str(error))

    context = {
        "stock": stock,
        "page_title": f"Adjust Stock - {stock.variant.sku}",
    }

    return render(request, "inventory/stock_adjust.html", context)