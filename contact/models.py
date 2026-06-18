from django.db import models
from django.utils import timezone


class ContactProfile(models.Model):
    name = models.CharField(
        max_length=120,
        default="Buniadi",
        help_text="Brand/contact display name.",
    )
    tagline = models.CharField(max_length=180, blank=True)

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    whatsapp = models.CharField(max_length=30, blank=True)

    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="Bangladesh")

    map_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)

    support_hours = models.CharField(
        max_length=180,
        blank=True,
        help_text="Example: Sat-Thu, 10:00 AM - 8:00 PM",
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Contact Profile"
        verbose_name_plural = "Contact Profiles"
        ordering = ["-is_active", "-updated_at"]

    def __str__(self):
        return self.name


class ContactFAQ(models.Model):
    question = models.CharField(max_length=220)
    answer = models.TextField()

    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Contact FAQ"
        verbose_name_plural = "Contact FAQs"
        ordering = ["sort_order", "id"]
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["sort_order"]),
        ]

    def __str__(self):
        return self.question


class ContactMessage(models.Model):
    class InquiryType(models.TextChoices):
        PRODUCT_QUESTION = "product_question", "Product Question"
        DELIVERY_SUPPORT = "delivery_support", "Delivery Support"
        CUSTOM_ORDER = "custom_order", "Custom Order"
        RETURN_EXCHANGE = "return_exchange", "Return / Exchange"
        COLLABORATION = "collaboration", "Collaboration"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        NEW = "new", "New"
        IN_PROGRESS = "in_progress", "In Progress"
        REPLIED = "replied", "Replied"
        CLOSED = "closed", "Closed"
        SPAM = "spam", "Spam"

    full_name = models.CharField(max_length=160)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)

    inquiry_type = models.CharField(
        max_length=40,
        choices=InquiryType.choices,
        default=InquiryType.OTHER,
    )
    subject = models.CharField(max_length=180)
    message = models.TextField()

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.NEW,
    )

    admin_note = models.TextField(blank=True)

    user = models.ForeignKey(
        "accounts.CustomUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contact_messages",
    )

    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    replied_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["inquiry_type"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return f"{self.full_name} - {self.subject}"