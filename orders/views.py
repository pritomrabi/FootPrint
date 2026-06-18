from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from cart.selectors import get_cart_context

from .models import Order
from .selectors import (
    get_order_detail,
    get_orders_for_user,
    get_recent_orders,
)
from .services import change_order_status, create_order_from_cart


def checkout_view(request):
    cart_context = get_cart_context(request)

    if cart_context["cart_count"] <= 0:
        messages.warning(request, "Your cart is empty.")
        return redirect("cart:cart_detail")

    quote = cart_context["quote"]

    if quote.get("coupon_error"):
        messages.warning(request, quote["coupon_error"])

    initial = {
        "full_name": "",
        "email": "",
        "phone": "",
    }

    if request.user.is_authenticated:
        initial["full_name"] = getattr(request.user, "get_full_name", lambda: "")() or getattr(request.user, "username", "")
        initial["email"] = getattr(request.user, "email", "") or ""
        initial["phone"] = getattr(request.user, "phone", "") or ""

    if request.method == "POST":
        required_fields = [
            "full_name",
            "phone",
            "city",
            "address_line",
            "payment_method",
        ]

        missing_fields = [
            field for field in required_fields if not request.POST.get(field, "").strip()
        ]

        if missing_fields:
            messages.error(request, "Please fill all required fields.")
        else:
            try:
                order = create_order_from_cart(
                    request=request,
                    form_data=request.POST,
                )

                messages.success(request, f"Order {order.order_number} placed successfully.")
                return redirect("orders:order_success", order_number=order.order_number)

            except ValidationError as error:
                messages.error(
                    request,
                    error.messages[0] if hasattr(error, "messages") else str(error),
                )
            except Exception as error:
                messages.error(request, f"Could not place order: {error}")

    context = {
        **cart_context,
        "quote": quote,
        "initial": initial,
        "page_title": "Checkout",
    }

    return render(request, "orders/checkout.html", context)


def order_success_view(request, order_number):
    order = get_order_detail(order_number)

    if order is None:
        messages.error(request, "Order not found.")
        return redirect("cart:cart_detail")

    context = {
        "order": order,
        "page_title": "Order Success",
    }

    return render(request, "orders/order_success.html", context)


def order_detail_view(request, order_number):
    order = get_order_detail(order_number)

    if order is None:
        messages.error(request, "Order not found.")
        return redirect("cart:cart_detail")

    context = {
        "order": order,
        "page_title": f"Order {order.order_number}",
    }

    return render(request, "orders/order_detail.html", context)


def my_orders_view(request):
    if not request.user.is_authenticated:
        messages.warning(request, "Please login to see your orders.")
        return redirect("accounts:login")

    orders = get_orders_for_user(request.user)

    context = {
        "orders": orders,
        "page_title": "My Orders",
        "is_staff_list": False,
    }

    return render(request, "orders/order_list.html", context)


@staff_member_required
def staff_order_list_view(request):
    status = request.GET.get("status", "").strip()

    if status:
        orders = Order.objects.filter(status=status).order_by("-created_at")
    else:
        orders = get_recent_orders(limit=100)

    context = {
        "orders": orders,
        "page_title": "Manage Orders",
        "is_staff_list": True,
        "selected_status": status,
        "status_choices": Order.Status.choices,
    }

    return render(request, "orders/order_list.html", context)


@staff_member_required
@require_POST
def staff_order_status_update_view(request, order_number):
    order = get_order_detail(order_number)

    if order is None:
        messages.error(request, "Order not found.")
        return redirect("orders:staff_order_list")

    new_status = request.POST.get("status", "").strip()
    message = request.POST.get("message", "").strip()

    valid_statuses = [choice[0] for choice in Order.Status.choices]

    if new_status not in valid_statuses:
        messages.error(request, "Invalid order status.")
        return redirect("orders:staff_order_list")

    change_order_status(
        order=order,
        new_status=new_status,
        user=request.user,
        message=message or "Status updated from staff panel.",
    )

    messages.success(request, f"Order {order.order_number} status updated.")
    return redirect("orders:order_detail", order_number=order.order_number)