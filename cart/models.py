from django.conf import settings
from django.db import models
from django.utils import timezone


class Cart(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="carts",
    )
    session_key = models.CharField(max_length=120, blank=True, null=True)

    coupon_code = models.CharField(max_length=80, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cart"
        verbose_name_plural = "Carts"
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["session_key"]),
            models.Index(fields=["is_active"]),
            models.Index(fields=["user", "is_active"]),
        ]

    def __str__(self):
        if self.user:
            return f"Cart #{self.pk} - {self.user}"
        return f"Cart #{self.pk} - Session {self.session_key or 'N/A'}"


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items",
    )
    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.CASCADE,
        related_name="cart_items",
    )

    quantity = models.PositiveIntegerField(default=1)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cart Item"
        verbose_name_plural = "Cart Items"
        unique_together = ("cart", "variant")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.variant.sku} x {self.quantity}"