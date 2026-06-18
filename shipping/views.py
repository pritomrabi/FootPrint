from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from orders.models import Order

from .models import CourierProvider, Shipment
from .selectors import (
    get_active_couriers,
    get_pending_shipments,
    get_recent_shipments,
    get_shipment_by_number,
    get_shipment_timeline,
)
from .services import (
    assign_courier,
    create_shipment_for_order,
    update_shipment_status,
)


@staff_member_required
def shipment_list_view(request):
    status = request.GET.get("status", "").strip()

    if status:
        shipments = Shipment.objects.select_related("order", "courier").filter(
            status=status
        ).order_by("-created_at")
    else:
        shipments = get_recent_shipments(limit=100)

    context = {
        "page_title": "Shipments",
        "shipments": shipments,
        "pending_shipments": get_pending_shipments(),
        "status_choices": Shipment.Status.choices,
        "selected_status": status,
    }

    return render(request, "shipping/shipment_list.html", context)


@staff_member_required
def shipment_detail_view(request, shipment_number):
    shipment = get_shipment_by_number(shipment_number)

    if shipment is None:
        messages.error(request, "Shipment not found.")
        return redirect("shipping:shipment_list")

    context = {
        "page_title": shipment.shipment_number,
        "shipment": shipment,
        "timeline": get_shipment_timeline(shipment),
    }

    return render(request, "shipping/shipment_detail.html", context)


@staff_member_required
def shipment_create_view(request, order_number):
    order = (
        Order.objects.select_related("address")
        .filter(order_number=order_number)
        .first()
    )

    if order is None:
        messages.error(request, "Order not found.")
        return redirect("shipping:shipment_list")

    existing = getattr(order, "shipment", None)

    if existing:
        messages.info(request, "Shipment already exists for this order.")
        return redirect("shipping:shipment_detail", shipment_number=existing.shipment_number)

    couriers = get_active_couriers()

    if request.method == "POST":
        courier_id = request.POST.get("courier")
        tracking_code = request.POST.get("tracking_code", "").strip()
        shipping_cost = request.POST.get("shipping_cost", "").strip()
        note = request.POST.get("note", "").strip()

        courier = None

        if courier_id:
            courier = CourierProvider.objects.filter(pk=courier_id, is_active=True).first()

        try:
            shipment = create_shipment_for_order(
                order=order,
                courier=courier,
                tracking_code=tracking_code,
                shipping_cost=shipping_cost if shipping_cost else None,
                user=request.user,
                note=note,
            )

            messages.success(request, f"Shipment {shipment.shipment_number} created.")
            return redirect(
                "shipping:shipment_detail",
                shipment_number=shipment.shipment_number,
            )

        except ValidationError as error:
            messages.error(
                request,
                error.messages[0] if hasattr(error, "messages") else str(error),
            )
        except Exception as error:
            messages.error(request, f"Could not create shipment: {error}")

    context = {
        "page_title": "Create Shipment",
        "order": order,
        "couriers": couriers,
    }

    return render(request, "shipping/shipment_create.html", context)


@staff_member_required
def shipment_update_view(request, shipment_number):
    shipment = get_shipment_by_number(shipment_number)

    if shipment is None:
        messages.error(request, "Shipment not found.")
        return redirect("shipping:shipment_list")

    couriers = get_active_couriers()

    if request.method == "POST":
        courier_id = request.POST.get("courier")
        tracking_code = request.POST.get("tracking_code", "").strip()
        status = request.POST.get("status", "").strip()
        message = request.POST.get("message", "").strip()
        location = request.POST.get("location", "").strip()
        note = request.POST.get("note", "").strip()

        try:
            courier = None

            if courier_id:
                courier = CourierProvider.objects.filter(pk=courier_id, is_active=True).first()

            assign_courier(
                shipment=shipment,
                courier=courier,
                tracking_code=tracking_code,
                user=request.user,
            )

            shipment.refresh_from_db()

            if note:
                shipment.note = note
                shipment.save(update_fields=["note", "updated_at"])

            if status:
                update_shipment_status(
                    shipment=shipment,
                    new_status=status,
                    message=message,
                    location=location,
                    user=request.user,
                    raw_payload={
                        "source": "staff_manual_update",
                    },
                )

            messages.success(request, "Shipment updated successfully.")
            return redirect(
                "shipping:shipment_detail",
                shipment_number=shipment.shipment_number,
            )

        except ValidationError as error:
            messages.error(
                request,
                error.messages[0] if hasattr(error, "messages") else str(error),
            )
        except Exception as error:
            messages.error(request, f"Could not update shipment: {error}")

    context = {
        "page_title": "Update Shipment",
        "shipment": shipment,
        "couriers": couriers,
        "status_choices": Shipment.Status.choices,
        "timeline": get_shipment_timeline(shipment),
    }

    return render(request, "shipping/shipment_update.html", context)


def shipment_tracking_public_view(request, shipment_number):
    shipment = get_shipment_by_number(shipment_number)

    if shipment is None:
        messages.error(request, "Shipment not found.")
        return redirect("cart:cart_detail")

    context = {
        "page_title": f"Track {shipment.shipment_number}",
        "shipment": shipment,
        "timeline": get_shipment_timeline(shipment),
        "is_public_tracking": True,
    }

    return render(request, "shipping/shipment_detail.html", context)