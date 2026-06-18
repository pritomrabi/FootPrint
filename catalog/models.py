from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)

    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
    )

    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="footprint/catalog/categories/",
        blank=True,
        null=True,
    )

    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["sort_order", "name"]

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} → {self.name}"
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:category_detail", kwargs={"slug": self.slug})


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
    )

    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)

    short_description = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)

    material = models.CharField(max_length=180, blank=True)
    care_instruction = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=False)
    is_best_seller = models.BooleanField(default=False)

    meta_title = models.CharField(max_length=180, blank=True)
    meta_description = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:product_detail", kwargs={"slug": self.slug})

    @property
    def default_variant(self):
        default = self.variants.filter(is_active=True, is_default=True).first()
        if default:
            return default
        return self.variants.filter(is_active=True).order_by("sort_order", "id").first()

    @property
    def primary_image(self):
        variant = self.default_variant

        if variant and variant.image:
            return variant.image

        media = self.media.filter(
            is_active=True,
            media_type=ProductMedia.MediaType.IMAGE,
            image__isnull=False,
        ).order_by("sort_order", "id").first()

        if media and media.image:
            return media.image

        return None


class ProductVariant(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants",
    )

    sku = models.CharField(max_length=80, unique=True)
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, blank=True)

    regular_price = models.DecimalField(max_digits=10, decimal_places=2)
    sale_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )

    currency = models.CharField(max_length=10, default="BDT")

    image = models.ImageField(
        upload_to="footprint/catalog/variants/",
        blank=True,
        null=True,
    )

    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Product Variant"
        verbose_name_plural = "Product Variants"
        ordering = ["product", "sort_order", "id"]
        indexes = [
            models.Index(fields=["sku"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.product.slug}-{self.name}")[:160]
            self.slug = base_slug

        super().save(*args, **kwargs)

        if self.is_default:
            ProductVariant.objects.exclude(pk=self.pk).filter(
                product=self.product,
                is_default=True,
            ).update(is_default=False)

    @property
    def current_price(self):
        if self.sale_price is not None:
            return self.sale_price
        return self.regular_price

    @property
    def has_sale_price(self):
        return self.sale_price is not None and self.sale_price < self.regular_price


class ProductMedia(models.Model):
    class MediaType(models.TextChoices):
        IMAGE = "image", "Image"
        VIDEO = "video", "Video"

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="media",
    )
    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.CASCADE,
        related_name="media",
        null=True,
        blank=True,
    )

    media_type = models.CharField(
        max_length=20,
        choices=MediaType.choices,
        default=MediaType.IMAGE,
    )

    image = models.ImageField(
        upload_to="footprint/catalog/product-media/",
        blank=True,
        null=True,
    )
    video_url = models.URLField(blank=True)

    alt_text = models.CharField(max_length=180, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Product Media"
        verbose_name_plural = "Product Media"
        ordering = ["product", "sort_order", "id"]

    def __str__(self):
        return f"{self.product.name} - {self.media_type}"


class ProductAttribute(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)

    is_filterable = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Product Attribute"
        verbose_name_plural = "Product Attributes"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class ProductAttributeValue(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="attribute_values",
        null=True,
        blank=True,
    )
    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.CASCADE,
        related_name="attribute_values",
        null=True,
        blank=True,
    )

    attribute = models.ForeignKey(
        ProductAttribute,
        on_delete=models.CASCADE,
        related_name="values",
    )

    value = models.CharField(max_length=180)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Product Attribute Value"
        verbose_name_plural = "Product Attribute Values"
        ordering = ["sort_order", "attribute__name"]
        indexes = [
            models.Index(fields=["value"]),
        ]

    def __str__(self):
        owner = self.product or self.variant
        return f"{owner} - {self.attribute.name}: {self.value}"


class ProductAttributeOption(models.Model):
    """
    Master/reference list for attribute values (e.g. predefined colors with
    hex codes, or a clean size/gender list). This is intentionally
    decoupled from ProductAttributeValue (which stays free-text per
    product/variant) -- it exists purely as a single source of truth for
    hex codes, admin dropdown consistency, and frontend swatch rendering.
    """

    attribute = models.ForeignKey(
        ProductAttribute,
        on_delete=models.CASCADE,
        related_name="options",
    )

    value = models.CharField(max_length=180)
    hex_code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Hex color code (e.g. #000000). Leave blank for non-color attributes.",
    )
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Attribute Option"
        verbose_name_plural = "Attribute Options"
        ordering = ["attribute", "sort_order", "value"]
        unique_together = ("attribute", "value")

    def __str__(self):
        if self.hex_code:
            return f"{self.attribute.name}: {self.value} ({self.hex_code})"
        return f"{self.attribute.name}: {self.value}"


class ProductCollection(models.Model):
    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True)
    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="footprint/catalog/collections/",
        blank=True,
        null=True,
    )

    products = models.ManyToManyField(
        Product,
        blank=True,
        related_name="collections",
    )

    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Product Collection"
        verbose_name_plural = "Product Collections"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name