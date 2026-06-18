from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone

class DiscountType(models.TextChoices):
    PERCENTAGE = "percentage", "Percentage"
    FIXED = "fixed", "Fixed Amount"
    FREE_SHIPPING = "free_shipping", "Free Shipping"


class LivePricingMixin(models.Model):
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True

    @property
    def is_live(self):
        if not self.is_active:
            return False

        now = timezone.now()

        if self.starts_at and self.starts_at > now:
            return False

        if self.ends_at and self.ends_at < now:
            return False

        return True


class Campaign(LivePricingMixin):
    name = models.CharField(max_length=160)
    code = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    discount_type = models.CharField(
        max_length=30,
        choices=DiscountType.choices,
        default=DiscountType.PERCENTAGE,
    )
    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    max_discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )

    products = models.ManyToManyField(
        "catalog.Product",
        blank=True,
        related_name="pricing_campaigns",
    )
    categories = models.ManyToManyField(
        "catalog.Category",
        blank=True,
        related_name="pricing_campaigns",
    )
    collections = models.ManyToManyField(
        "catalog.ProductCollection",
        blank=True,
        related_name="pricing_campaigns",
    )

    priority = models.PositiveIntegerField(
        default=0,
        help_text="Higher priority campaigns are checked first.",
    )

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Campaign"
        verbose_name_plural = "Campaigns"
        ordering = ["-priority", "-created_at"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["discount_type"]),
            models.Index(fields=["is_active"]),
            models.Index(fields=["priority"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def save(self, *args, **kwargs):
        if self.code:
            self.code = self.code.strip().lower()
        super().save(*args, **kwargs)


class Coupon(LivePricingMixin):
    code = models.CharField(max_length=80, unique=True)
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)

    discount_type = models.CharField(
        max_length=30,
        choices=DiscountType.choices,
        default=DiscountType.PERCENTAGE,
    )
    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    max_discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )

    minimum_order_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    usage_limit = models.PositiveIntegerField(null=True, blank=True)
    per_user_limit = models.PositiveIntegerField(null=True, blank=True)

    products = models.ManyToManyField(
        "catalog.Product",
        blank=True,
        related_name="pricing_coupons",
    )
    categories = models.ManyToManyField(
        "catalog.Category",
        blank=True,
        related_name="pricing_coupons",
    )
    collections = models.ManyToManyField(
        "catalog.ProductCollection",
        blank=True,
        related_name="pricing_coupons",
    )

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Coupon"
        verbose_name_plural = "Coupons"
        ordering = ["code"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["discount_type"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.code} - {self.title}"

    def save(self, *args, **kwargs):
        if self.code:
            self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    @property
    def total_redemptions(self):
        return self.redemptions.count()


class CouponRedemption(models.Model):
    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.CASCADE,
        related_name="redemptions",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="coupon_redemptions",
    )

    order_reference = models.CharField(max_length=120, blank=True)
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Coupon Redemption"
        verbose_name_plural = "Coupon Redemptions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["order_reference"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.coupon.code} - {self.discount_amount}"