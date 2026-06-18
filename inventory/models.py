from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class InventoryStock(models.Model):
    variant = models.OneToOneField(
        "catalog.ProductVariant",
        on_delete=models.CASCADE,
        related_name="inventory_stock",
    )

    available_quantity = models.PositiveIntegerField(default=0)
    reserved_quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5)

    is_tracking_enabled = models.BooleanField(default=True)
    allow_backorder = models.BooleanField(default=False)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Inventory Stock"
        verbose_name_plural = "Inventory Stocks"
        ordering = ["variant__product__name", "variant__sku"]
        indexes = [
            models.Index(fields=["available_quantity"]),
            models.Index(fields=["reserved_quantity"]),
            models.Index(fields=["is_tracking_enabled"]),
            models.Index(fields=["allow_backorder"]),
        ]

    def __str__(self):
        return f"{self.variant.sku} - Available: {self.available_quantity}, Reserved: {self.reserved_quantity}"

    @property
    def total_quantity(self):
        return self.available_quantity + self.reserved_quantity

    @property
    def available_to_sell(self):
        if not self.is_tracking_enabled:
            return 999999

        if self.allow_backorder:
            return self.available_quantity

        return max(self.available_quantity, 0)

    @property
    def is_low_stock(self):
        if not self.is_tracking_enabled:
            return False

        if self.available_quantity <= 0:
            return False

        return self.available_quantity <= self.low_stock_threshold

    @property
    def is_out_of_stock(self):
        if not self.is_tracking_enabled:
            return False

        return self.available_quantity <= 0 and not self.allow_backorder

    def can_reserve(self, quantity):
        if quantity <= 0:
            return False

        if not self.is_tracking_enabled:
            return True

        if self.allow_backorder:
            return True

        return self.available_quantity >= quantity

    def clean(self):
        if self.available_quantity < 0:
            raise ValidationError("Available quantity cannot be negative.")

        if self.reserved_quantity < 0:
            raise ValidationError("Reserved quantity cannot be negative.")

        if self.low_stock_threshold < 0:
            raise ValidationError("Low stock threshold cannot be negative.")


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        STOCK_IN = "stock_in", "Stock In"
        STOCK_OUT = "stock_out", "Stock Out"
        MANUAL_ADJUST = "manual_adjust", "Manual Adjust"
        ORDER_RESERVED = "order_reserved", "Order Reserved"
        ORDER_RELEASED = "order_released", "Order Released"
        ORDER_CONFIRMED = "order_confirmed", "Order Confirmed"
        ORDER_CANCELLED = "order_cancelled", "Order Cancelled"
        RETURN_ADDED = "return_added", "Return Added"
        DAMAGE_REMOVED = "damage_removed", "Damage Removed"

    stock = models.ForeignKey(
        InventoryStock,
        on_delete=models.CASCADE,
        related_name="movements",
    )
    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.CASCADE,
        related_name="stock_movements",
    )

    movement_type = models.CharField(
        max_length=40,
        choices=MovementType.choices,
    )

    quantity = models.PositiveIntegerField()

    before_available = models.PositiveIntegerField()
    after_available = models.PositiveIntegerField()

    before_reserved = models.PositiveIntegerField()
    after_reserved = models.PositiveIntegerField()

    reason = models.TextField(blank=True)

    reference_type = models.CharField(max_length=80, blank=True, null=True)
    reference_id = models.CharField(max_length=120, blank=True, null=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="stock_movements",
    )

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Stock Movement"
        verbose_name_plural = "Stock Movements"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["movement_type"]),
            models.Index(fields=["reference_type", "reference_id"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.variant.sku} - {self.get_movement_type_display()} - {self.quantity}"