from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class PaymentIntent(models.Model):
    class Gateway(models.TextChoices):
        COD = "cod", "Cash on Delivery"
        BKASH = "bkash", "bKash"
        NAGAD = "nagad", "Nagad"
        SSLCOMMERZ = "sslcommerz", "SSLCommerz"
        CARD = "card", "Card"
        MANUAL = "manual", "Manual"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"
        REFUNDED = "refunded", "Refunded"

    order = models.OneToOneField(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="payment_intent",
    )

    intent_number = models.CharField(max_length=40, unique=True)

    gateway = models.CharField(
        max_length=30,
        choices=Gateway.choices,
        default=Gateway.COD,
    )
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING,
    )

    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    currency = models.CharField(max_length=10, default="BDT")

    idempotency_key = models.CharField(
        max_length=160,
        unique=True,
        blank=True,
        null=True,
    )

    gateway_reference = models.CharField(max_length=160, blank=True)
    checkout_url = models.URLField(blank=True)

    raw_request = models.JSONField(default=dict, blank=True)
    raw_response = models.JSONField(default=dict, blank=True)

    error_message = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_payment_intents",
    )

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    paid_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Payment Intent"
        verbose_name_plural = "Payment Intents"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["intent_number"]),
            models.Index(fields=["gateway"]),
            models.Index(fields=["status"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.intent_number} - {self.order.order_number}"


class PaymentTransaction(models.Model):
    class TransactionType(models.TextChoices):
        AUTHORIZATION = "authorization", "Authorization"
        CAPTURE = "capture", "Capture"
        PAYMENT = "payment", "Payment"
        REFUND = "refund", "Refund"
        MANUAL_UPDATE = "manual_update", "Manual Update"
        CALLBACK = "callback", "Callback"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    intent = models.ForeignKey(
        PaymentIntent,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="payment_transactions",
    )

    transaction_number = models.CharField(max_length=40, unique=True)

    transaction_type = models.CharField(
        max_length=30,
        choices=TransactionType.choices,
    )
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING,
    )

    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    currency = models.CharField(max_length=10, default="BDT")

    gateway_reference = models.CharField(max_length=160, blank=True)
    provider_transaction_id = models.CharField(max_length=180, blank=True)

    raw_payload = models.JSONField(default=dict, blank=True)

    note = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_payment_transactions",
    )

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Payment Transaction"
        verbose_name_plural = "Payment Transactions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["transaction_number"]),
            models.Index(fields=["transaction_type"]),
            models.Index(fields=["status"]),
            models.Index(fields=["provider_transaction_id"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.transaction_number} - {self.status}"


class PaymentEvent(models.Model):
    intent = models.ForeignKey(
        PaymentIntent,
        on_delete=models.CASCADE,
        related_name="events",
    )
    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="payment_events",
    )

    event_type = models.CharField(max_length=80)
    message = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_payment_events",
    )

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Payment Event"
        verbose_name_plural = "Payment Events"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["event_type"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.intent.intent_number} - {self.event_type}"