from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


class ProductReview(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        SPAM = "spam", "Spam"

    class Source(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        ADMIN = "admin", "Admin"
        IMPORTED = "imported", "Imported"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="product_reviews",
    )

    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews",
    )

    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews",
    )
    order_item = models.ForeignKey(
        "orders.OrderItem",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviews",
    )

    rating = models.PositiveSmallIntegerField(
        help_text="Rating must be between 1 and 5."
    )
    title = models.CharField(max_length=180)
    comment = models.TextField()

    customer_name = models.CharField(max_length=160, blank=True)
    customer_email = models.EmailField(blank=True)

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING,
    )
    source = models.CharField(
        max_length=30,
        choices=Source.choices,
        default=Source.CUSTOMER,
    )

    is_verified_purchase = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)

    admin_note = models.TextField(blank=True)

    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Product Review"
        verbose_name_plural = "Product Reviews"
        ordering = ["-is_featured", "-created_at"]
        indexes = [
            models.Index(fields=["product", "status"]),
            models.Index(fields=["rating"]),
            models.Index(fields=["status"]),
            models.Index(fields=["source"]),
            models.Index(fields=["created_at"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["order_item"],
                condition=Q(order_item__isnull=False),
                name="unique_review_per_order_item",
            )
        ]

    def __str__(self):
        return f"{self.product} - {self.rating}★"

    def save(self, *args, **kwargs):
        if self.rating < 1:
            self.rating = 1

        if self.rating > 5:
            self.rating = 5

        if self.status == self.Status.APPROVED and not self.approved_at:
            self.approved_at = timezone.now()

        if self.user and not self.customer_email:
            self.customer_email = getattr(self.user, "email", "") or ""

        if self.user and not self.customer_name:
            self.customer_name = (
                getattr(self.user, "display_name", "")
                or getattr(self.user, "username", "")
                or getattr(self.user, "email", "")
            )

        super().save(*args, **kwargs)


class ReviewImage(models.Model):
    review = models.ForeignKey(
        ProductReview,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(upload_to="footprint/reviews/")
    alt_text = models.CharField(max_length=180, blank=True)

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Review Image"
        verbose_name_plural = "Review Images"
        ordering = ["id"]

    def __str__(self):
        return self.alt_text or f"Review image #{self.pk}"