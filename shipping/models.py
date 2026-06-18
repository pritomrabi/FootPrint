from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class DeliveryZone(models.Model):
    name = models.CharField(max_length=140)

    division = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    area = models.CharField(max_length=120, blank=True)

    base_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    estimated_days_min = models.PositiveIntegerField(default=1)
    estimated_days_max = models.PositiveIntegerField(default=3)

    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Delivery Zone"
        verbose_name_plural = "Delivery Zones"
        ordering = ["sort_order", "name"]
        indexes = [
            models.Index(fields=["division"]),
            models.Index(fields=["city"]),
            models.Index(fields=["area"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        parts = [self.name]

        location = ", ".join(
            item for item in [self.area, self.city, self.division] if item
        )

        if location:
            parts.append(location)

        return " - ".join(parts)


class CourierProvider(models.Model):
    name = models.CharField(max_length=140)
    code = models.SlugField(max_length=80, unique=True)

    phone = models.CharField(max_length=30, blank=True)
    website_url = models.URLField(blank=True)
    tracking_url_template = models.CharField(
        max_length=255,
        blank=True,
        help_text="Example: https://courier.com/track/{tracking_code}",
    )

    is_active = models.BooleanField(default=True)
    supports_api = models.BooleanField(default=False)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Courier Provider"
        verbose_name_plural = "Courier Providers"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return self.name


class Shipment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        READY_TO_SHIP = "ready_to_ship", "Ready to Ship"
        HANDED_TO_COURIER = "handed_to_courier", "Handed to Courier"
        IN_TRANSIT = "in_transit", "In Transit"
        OUT_FOR_DELIVERY = "out_for_delivery", "Out for Delivery"
        DELIVERED = "delivered", "Delivered"
        FAILED_DELIVERY = "failed_delivery", "Failed Delivery"
        RETURNED = "returned", "Returned"
        CANCELLED = "cancelled", "Cancelled"

    shipment_number = models.CharField(max_length=40, unique=True)

    order = models.OneToOneField(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="shipment",
    )

    courier = models.ForeignKey(
        CourierProvider,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipments",
    )

    status = models.CharField(
        max_length=40,
        choices=Status.choices,
        default=Status.PENDING,
    )

    tracking_code = models.CharField(max_length=160, blank=True)
    tracking_url = models.URLField(blank=True)

    shipping_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    expected_delivery_date = models.DateField(null=True, blank=True)

    note = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_shipments",
    )

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Shipment"
        verbose_name_plural = "Shipments"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["shipment_number"]),
            models.Index(fields=["status"]),
            models.Index(fields=["tracking_code"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.shipment_number} - {self.order.order_number}"


class ShipmentTimeline(models.Model):
    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.CASCADE,
        related_name="timeline",
    )

    status = models.CharField(max_length=40)
    title = models.CharField(max_length=160)
    message = models.TextField(blank=True)
    location = models.CharField(max_length=160, blank=True)
    raw_payload = models.JSONField(default=dict, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="shipment_timeline_entries",
    )

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Shipment Timeline"
        verbose_name_plural = "Shipment Timelines"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.shipment.shipment_number} - {self.title}"