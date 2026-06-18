from .models import CourierProvider, DeliveryZone, Shipment, ShipmentTimeline


def get_recent_shipments(limit=30):
    return (
        Shipment.objects.select_related(
            "order",
            "courier",
            "created_by",
        )
        .order_by("-created_at")[:limit]
    )


def get_shipment_by_number(shipment_number):
    return (
        Shipment.objects.select_related(
            "order",
            "order__address",
            "courier",
            "created_by",
        )
        .prefetch_related("timeline")
        .filter(shipment_number=shipment_number)
        .first()
    )


def get_shipment_for_order(order):
    return (
        Shipment.objects.select_related(
            "order",
            "courier",
            "created_by",
        )
        .filter(order=order)
        .first()
    )


def get_shipments_by_status(status):
    return (
        Shipment.objects.select_related("order", "courier")
        .filter(status=status)
        .order_by("-created_at")
    )


def get_pending_shipments():
    return (
        Shipment.objects.select_related("order", "courier")
        .filter(
            status__in=[
                Shipment.Status.PENDING,
                Shipment.Status.READY_TO_SHIP,
            ]
        )
        .order_by("-created_at")
    )


def get_delivered_shipments():
    return (
        Shipment.objects.select_related("order", "courier")
        .filter(status=Shipment.Status.DELIVERED)
        .order_by("-delivered_at")
    )


def get_active_delivery_zones():
    return DeliveryZone.objects.filter(is_active=True).order_by("sort_order", "name")


def get_active_couriers():
    return CourierProvider.objects.filter(is_active=True).order_by("name")


def get_shipment_timeline(shipment):
    return (
        ShipmentTimeline.objects.select_related("created_by")
        .filter(shipment=shipment)
        .order_by("-created_at")
    )