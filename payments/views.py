from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from orders.models import Order

from .models import PaymentIntent
from .selectors import (
    get_payment_events_for_intent,
    get_payment_intent_by_number,
    get_pending_cod_payments,
    get_recent_payment_intents,
    get_transactions_for_intent,
)
from .services import (
    cancel_payment_intent,
    get_or_create_payment_intent,
    mark_cod_collected,
    mark_payment_failed,
    mark_payment_succeeded,
)


@staff_member_required
def payment_overview_view(request):
    recent_intents = get_recent_payment_intents(limit=30)
    pending_cod_payments = get_pending_cod_payments()
    failed_payments = PaymentIntent.objects.select_related("order").filter(
        status=PaymentIntent.Status.FAILED
    ).order_by("-created_at")[:20]

    context = {
        "page_title": "Payment Overview",
        "recent_intents": recent_intents,
        "pending_cod_payments": pending_cod_payments,
        "failed_payments": failed_payments,
    }

    return render(request, "payments/payment_overview.html", context)


@staff_member_required
def payment_detail_view(request, intent_number):
    intent = get_payment_intent_by_number(intent_number)

    if intent is None:
        messages.error(request, "Payment intent not found.")
        return redirect("payments:overview")

    context = {
        "page_title": intent.intent_number,
        "intent": intent,
        "transactions": get_transactions_for_intent(intent),
        "events": get_payment_events_for_intent(intent),
    }

    return render(request, "payments/payment_detail.html", context)


@staff_member_required
def manual_payment_update_view(request, intent_number):
    intent = get_payment_intent_by_number(intent_number)

    if intent is None:
        messages.error(request, "Payment intent not found.")
        return redirect("payments:overview")

    if request.method == "POST":
        action = request.POST.get("action", "").strip()
        note = request.POST.get("note", "").strip()

        try:
            if action == "paid":
                mark_payment_succeeded(
                    intent=intent,
                    user=request.user,
                    gateway_reference=f"MANUAL-{intent.order.order_number}",
                    raw_payload={"source": "staff_manual_update"},
                    note=note or "Payment marked paid from staff panel.",
                )
                messages.success(request, "Payment marked as paid.")

            elif action == "failed":
                mark_payment_failed(
                    intent=intent,
                    user=request.user,
                    raw_payload={"source": "staff_manual_update"},
                    error_message=note or "Payment marked failed from staff panel.",
                )
                messages.success(request, "Payment marked as failed.")

            elif action == "cancelled":
                cancel_payment_intent(
                    intent=intent,
                    user=request.user,
                    reason=note or "Payment cancelled from staff panel.",
                )
                messages.success(request, "Payment cancelled.")

            else:
                messages.error(request, "Invalid payment action.")

            return redirect("payments:detail", intent_number=intent.intent_number)

        except ValidationError as error:
            messages.error(
                request,
                error.messages[0] if hasattr(error, "messages") else str(error),
            )

    context = {
        "page_title": "Manual Payment Update",
        "intent": intent,
    }

    return render(request, "payments/manual_payment_update.html", context)


@staff_member_required
@require_POST
def mark_order_cod_paid_view(request, order_number):
    order = Order.objects.filter(order_number=order_number).first()

    if order is None:
        messages.error(request, "Order not found.")
        return redirect("payments:overview")

    try:
        intent = mark_cod_collected(
            order=order,
            user=request.user,
            note="COD payment marked collected from staff action.",
        )
        messages.success(request, f"COD payment marked paid for order {order.order_number}.")
        return redirect("payments:detail", intent_number=intent.intent_number)

    except ValidationError as error:
        messages.error(
            request,
            error.messages[0] if hasattr(error, "messages") else str(error),
        )

    return redirect("payments:overview")


@staff_member_required
@require_POST
def create_intent_for_order_view(request, order_number):
    order = Order.objects.filter(order_number=order_number).first()

    if order is None:
        messages.error(request, "Order not found.")
        return redirect("payments:overview")

    gateway = request.POST.get("gateway", PaymentIntent.Gateway.COD)

    intent = get_or_create_payment_intent(
        order=order,
        gateway=gateway,
        user=request.user,
    )

    messages.success(request, f"Payment intent ready: {intent.intent_number}")
    return redirect("payments:detail", intent_number=intent.intent_number)