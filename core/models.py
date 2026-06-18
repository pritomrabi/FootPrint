from django.conf import settings
from django.db import models
from django.utils import timezone


class SiteSetting(models.Model):
    store_name = models.CharField(max_length=120, default="Buniadi")
    store_tagline = models.CharField(
        max_length=255,
        blank=True,
        default="Premium handcrafted jute pieces for natural living.",
    )

    currency_code = models.CharField(max_length=10, default="BDT")
    currency_symbol = models.CharField(max_length=10, default="TK")

    support_email = models.EmailField(blank=True)
    support_phone = models.CharField(max_length=30, blank=True)
    whatsapp_number = models.CharField(max_length=30, blank=True)

    default_delivery_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    free_delivery_enabled = models.BooleanField(default=False)
    minimum_order_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    maintenance_mode = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site Setting"
        verbose_name_plural = "Site Settings"
        ordering = ["-is_active", "-updated_at"]

    def __str__(self):
        status = "Active" if self.is_active else "Inactive"
        return f"{self.store_name} ({status})"

    def save(self, *args, **kwargs):
        """
        Core rule:
        Ideally only one active SiteSetting should exist.

        If this object is saved as active, all other SiteSetting rows
        will automatically become inactive.
        """
        super().save(*args, **kwargs)

        if self.is_active:
            SiteSetting.objects.exclude(pk=self.pk).filter(is_active=True).update(
                is_active=False
            )


class FeatureFlag(models.Model):
    key = models.SlugField(
        max_length=80,
        unique=True,
        help_text="Example: guest_checkout, wishlist, reviews",
    )
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_enabled = models.BooleanField(default=False)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Feature Flag"
        verbose_name_plural = "Feature Flags"
        ordering = ["key"]

    def __str__(self):
        status = "Enabled" if self.is_enabled else "Disabled"
        return f"{self.key} - {status}"


class AuditLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )

    action = models.CharField(max_length=80)
    model_name = models.CharField(max_length=120, blank=True)
    object_id = models.CharField(max_length=120, blank=True)
    message = models.TextField()

    ip_address = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["action"]),
            models.Index(fields=["model_name"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.action} - {self.created_at:%Y-%m-%d %H:%M}"