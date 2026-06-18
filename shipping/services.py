from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from core.utils import get_site_setting
from orders.models import Order
from orders.services import change_order_status

from .models import CourierProvider, DeliveryZone, Shipment, ShipmentTimeline


def clean_user(user):
    if user is not None and not getattr(user, "is_authenticated", False):
        return None
    return user


def money(value):
    if value is None:
        value = Decimal("0.00")

    if not isinstance(value, Decimal):
        value = Decimal(str(value))

    return value.quantize(Decimal("0.01"))


def generate_shipment_number():
    today = timezone.now().strftime("%Y%m%d")
    prefix = f"SHP-{today}"

    last_shipment = (
        Shipment.objects.filter(shipment_number__startswith=prefix)
        .order_by("-id")
        .first()
    )

    if not last_shipment:
        return f"{prefix}-000001"

    try:
        last_serial = int(last_shipment.shipment_number.split("-")[-1])
    except (TypeError, ValueError):
        last_serial = 0

    return f"{prefix}-{last_serial + 1:06d}"


def build_tracking_url(courier, tracking_code):
    if not courier or not tracking_code:
        return ""

    template = courier.tracking_url_template or ""

    if not template:
        return ""

    if "{tracking_code}" in template:
        return template.replace("{tracking_code}", tracking_code)

    return f"{template.rstrip('/')}/{tracking_code}"


def create_timeline(
    shipment,
    status,
    title,
    message="",
    location="",
    raw_payload=None,
    user=None,
):
    user = clean_user(user)

    if raw_payload is None:
        raw_payload = {}

    return ShipmentTimeline.objects.create(
        shipment=shipment,
        status=status,
        title=title,
        message=message or "",
        location=location or "",
        raw_payload=raw_payload,
        created_by=user,
    )


@transaction.atomic
def create_shipment_for_order(
    order,
    courier=None,
    tracking_code="",
    shipping_cost=None,
    user=None,
    note="",
):
    user = clean_user(user)

    existing = Shipment.objects.select_for_update().filter(order=order).first()

    if existing:
        return existing

    if shipping_cost is None:
        shipping_cost = order.delivery_fee

    tracking_url = build_tracking_url(courier, tracking_code)

    shipment = Shipment.objects.create(
        shipment_number=generate_shipment_number(),
        order=order,
        courier=courier,
        status=Shipment.Status.PENDING,
        tracking_code=tracking_code or "",
        tracking_url=tracking_url,
        shipping_cost=money(shipping_cost),
        note=note or "",
        created_by=user,
    )

    create_timeline(
        shipment=shipment,
        status=shipment.status,
        title="Shipment created",
        message=note or "Shipment created manually by staff.",
        user=user,
    )

    if order.status in [Order.Status.CONFIRMED, Order.Status.PROCESSING]:
        change_order_status(
            order=order,
            new_status=Order.Status.PROCESSING,
            user=user,
            message="Shipment created. Order moved/kept in processing.",
        )

    return shipment


@transaction.atomic
def update_shipment_status(
    shipment,
    new_status,
    message="",
    location="",
    user=None,
    raw_payload=None,
):
    user = clean_user(user)

    valid_statuses = [choice[0] for choice in Shipment.Status.choices]

    if new_status not in valid_statuses:
        raise ValidationError("Invalid shipment status.")

    shipment = Shipment.objects.select_for_update().select_related("order").get(
        pk=shipment.pk
    )

    old_status = shipment.status
    shipment.status = new_status

    now = timezone.now()

    if new_status in [
        Shipment.Status.HANDED_TO_COURIER,
        Shipment.Status.IN_TRANSIT,
        Shipment.Status.OUT_FOR_DELIVERY,
    ] and not shipment.shipped_at:
        shipment.shipped_at = now

    if new_status == Shipment.Status.DELIVERED and not shipment.delivered_at:
        shipment.delivered_at = now

    shipment.save(
        update_fields=[
            "status",
            "shipped_at",
            "delivered_at",
            "updated_at",
        ]
    )

    create_timeline(
        shipment=shipment,
        status=new_status,
        title=f"Shipment status updated: {old_status} → {new_status}",
        message=message or "",
        location=location or "",
        raw_payload=raw_payload or {},
        user=user,
    )

    order = shipment.order

    if new_status in [
        Shipment.Status.HANDED_TO_COURIER,
        Shipment.Status.IN_TRANSIT,
        Shipment.Status.OUT_FOR_DELIVERY,
    ]:
        if order.status not in [
            Order.Status.SHIPPED,
            Order.Status.DELIVERED,
            Order.Status.CANCELLED,
            Order.Status.RETURNED,
        ]:
            change_order_status(
                order=order,
                new_status=Order.Status.SHIPPED,
                user=user,
                message="Shipment is now with courier / in transit.",
            )

    if new_status == Shipment.Status.DELIVERED:
        change_order_status(
            order=order,
            new_status=Order.Status.DELIVERED,
            user=user,
            message="Shipment delivered.",
        )

    if new_status == Shipment.Status.RETURNED:
        if order.status != Order.Status.DELIVERED:
            change_order_status(
                order=order,
                new_status=Order.Status.RETURNED,
                user=user,
                message="Shipment returned.",
            )

    if new_status == Shipment.Status.CANCELLED:
        if order.status not in [Order.Status.DELIVERED, Order.Status.RETURNED]:
            change_order_status(
                order=order,
                new_status=Order.Status.CANCELLED,
                user=user,
                message="Shipment cancelled.",
            )

    return shipment


@transaction.atomic
def assign_courier(shipment, courier, tracking_code="", user=None):
    user = clean_user(user)

    shipment = Shipment.objects.select_for_update().get(pk=shipment.pk)

    shipment.courier = courier
    shipment.tracking_code = tracking_code or ""
    shipment.tracking_url = build_tracking_url(courier, tracking_code)

    shipment.save(
        update_fields=[
            "courier",
            "tracking_code",
            "tracking_url",
            "updated_at",
        ]
    )

    create_timeline(
        shipment=shipment,
        status=shipment.status,
        title="Courier assigned",
        message=f"Courier assigned: {courier.name if courier else 'No courier'}",
        raw_payload={
            "courier": courier.code if courier else "",
            "tracking_code": tracking_code,
        },
        user=user,
    )

    return shipment


def normalize_text(value):
    return (value or "").strip().lower()


def get_delivery_zone_for_address(city="", area="", division=""):
    city_clean = normalize_text(city)
    area_clean = normalize_text(area)
    division_clean = normalize_text(division)

    zones = DeliveryZone.objects.filter(is_active=True).order_by("sort_order", "name")

    if area_clean and city_clean and division_clean:
        zone = zones.filter(
            area__iexact=area_clean,
            city__iexact=city_clean,
            division__iexact=division_clean,
        ).first()
        if zone:
            return zone

    if area_clean and city_clean:
        zone = zones.filter(area__iexact=area_clean, city__iexact=city_clean).first()
        if zone:
            return zone

    if city_clean:
        zone = zones.filter(city__iexact=city_clean, area="").first()
        if zone:
            return zone

        zone = zones.filter(city__iexact=city_clean).first()
        if zone:
            return zone

    if division_clean:
        zone = zones.filter(division__iexact=division_clean, city="", area="").first()
        if zone:
            return zone

        zone = zones.filter(division__iexact=division_clean).first()
        if zone:
            return zone

    return None


def calculate_delivery_fee_for_address(city="", area="", division=""):
    zone = get_delivery_zone_for_address(
        city=city,
        area=area,
        division=division,
    )

    if zone:
        return money(zone.base_fee)

    site_setting = get_site_setting()

    if site_setting.free_delivery_enabled:
        return money(0)

    return money(site_setting.default_delivery_fee)


def sync_with_courier_api(shipment):
    """
    Future courier API placeholder.

    Later this can connect with:
    - Pathao
    - Steadfast
    - RedX
    - Paperfly
    - eCourier

    For now, manual shipment update is the source of truth.
    """
    return {
        "implemented": False,
        "shipment_number": shipment.shipment_number,
        "message": "Courier API sync is not implemented yet.",
    }