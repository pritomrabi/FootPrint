from django.conf import settings
from django.db import models
from django.utils import timezone


class Wishlist(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wishlist",
    )

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Wishlist"
        verbose_name_plural = "Wishlists"
        ordering = ["-updated_at"]

    def __str__(self):
        return f"Wishlist - {self.user}"


class WishlistItem(models.Model):
    wishlist = models.ForeignKey(
        Wishlist,
        on_delete=models.CASCADE,
        related_name="items",
    )

    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.CASCADE,
        related_name="wishlist_items",
    )

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="wishlist_items",
    )

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Wishlist Item"
        verbose_name_plural = "Wishlist Items"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["wishlist", "product", "variant"],
                name="unique_wishlist_product_variant",
            )
        ]
        indexes = [
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        if self.variant:
            return f"{self.product.name} - {self.variant.name}"
        return self.product.name