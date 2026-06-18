from django.db import models
from django.utils import timezone


class PolicyPage(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=180, unique=True)

    nav_label = models.CharField(
        max_length=120,
        blank=True,
        help_text="Example: Privacy Policy. If empty, title will be used.",
    )

    eyebrow = models.CharField(
        max_length=120,
        default="Policies",
    )
    description = models.TextField(blank=True)

    intro_note = models.TextField(
        blank=True,
        default=(
            "This page provides customer-friendly policy information for Buniadi. "
            "It is written to help you understand our store practices and is not legal advice."
        ),
    )

    cta_title = models.CharField(max_length=180, blank=True)
    cta_description = models.TextField(blank=True)
    cta_primary_label = models.CharField(max_length=80, blank=True, default="Contact support")
    cta_primary_href = models.CharField(max_length=255, blank=True, default="/contact")
    cta_secondary_label = models.CharField(max_length=80, blank=True, default="Continue shopping")
    cta_secondary_href = models.CharField(max_length=255, blank=True, default="/shop")

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PUBLISHED,
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    last_updated = models.DateField(default=timezone.localdate)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Policy Page"
        verbose_name_plural = "Policy Pages"
        ordering = ["sort_order", "title"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["status", "is_active"]),
            models.Index(fields=["sort_order"]),
        ]

    def __str__(self):
        return self.nav_label or self.title

    @property
    def display_label(self):
        return self.nav_label or self.title

    @property
    def is_published(self):
        return self.is_active and self.status == self.Status.PUBLISHED


class PolicySection(models.Model):
    policy = models.ForeignKey(
        PolicyPage,
        on_delete=models.CASCADE,
        related_name="sections",
    )

    section_id = models.SlugField(
        max_length=160,
        help_text="Used for frontend anchor id. Example: information-we-collect",
    )
    title = models.CharField(max_length=180)
    content = models.TextField(blank=True)

    list_items = models.TextField(
        blank=True,
        help_text="One bullet point per line.",
    )

    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Policy Section"
        verbose_name_plural = "Policy Sections"
        ordering = ["sort_order", "id"]
        unique_together = ("policy", "section_id")
        indexes = [
            models.Index(fields=["policy", "is_active"]),
            models.Index(fields=["sort_order"]),
        ]

    def __str__(self):
        return f"{self.policy.title} - {self.title}"

    def get_list(self):
        if not self.list_items:
            return []

        return [
            item.strip()
            for item in self.list_items.splitlines()
            if item.strip()
        ]