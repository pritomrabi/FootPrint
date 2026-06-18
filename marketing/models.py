from django.db import models
from django.urls import reverse
from django.utils import timezone


class LiveContentMixin(models.Model):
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


class AnnouncementBar(LiveContentMixin):
    title = models.CharField(max_length=140)
    message = models.CharField(max_length=255)

    link_text = models.CharField(max_length=80, blank=True)
    link_url = models.CharField(max_length=255, blank=True)

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Announcement Bar"
        verbose_name_plural = "Announcement Bars"
        ordering = ["sort_order", "-created_at"]

    def __str__(self):
        return self.title

    def get_target_url(self):
        return self.link_url or "#"


class MarketingBanner(LiveContentMixin):
    class Placement(models.TextChoices):
        HOMEPAGE_HERO = "homepage_hero", "Homepage Hero"
        HOMEPAGE_MIDDLE = "homepage_middle", "Homepage Middle"
        SHOP_TOP = "shop_top", "Shop Top"
        CATEGORY_TOP = "category_top", "Category Top"
        PRODUCT_DETAIL = "product_detail", "Product Detail"
        CHECKOUT = "checkout", "Checkout"

    class LinkType(models.TextChoices):
        URL = "url", "URL"
        PRODUCT = "product", "Product"
        CATEGORY = "category", "Category"
        COLLECTION = "collection", "Collection"
        COUPON = "coupon", "Coupon"
        CAMPAIGN = "campaign", "Campaign"

    class MediaType(models.TextChoices):
        IMAGE = "image", "Image"
        VIDEO = "video", "Video"

    title = models.CharField(max_length=160)
    subtitle = models.CharField(max_length=180, blank=True)
    description = models.TextField(blank=True)

    eyebrow = models.CharField(
        max_length=120,
        blank=True,
        help_text="Small label above title. Example: Limited Time Offer",
    )

    trust_note = models.CharField(
        max_length=255,
        blank=True,
        help_text="Small trust note. Example: Cash on Delivery available.",
    )

    is_promotion = models.BooleanField(
        default=False,
        help_text="If enabled, frontend can show this as a promotion style banner.",
    )

    media_type = models.CharField(
        max_length=20,
        choices=MediaType.choices,
        default=MediaType.IMAGE,
    )

    image = models.ImageField(
        upload_to="footprint/marketing/banners/",
        blank=True,
        null=True,
    )
    mobile_image = models.ImageField(
        upload_to="footprint/marketing/banners/mobile/",
        blank=True,
        null=True,
    )

    video = models.FileField(
        upload_to="footprint/marketing/banners/videos/",
        blank=True,
        null=True,
        help_text="Upload MP4/WebM video for desktop banner.",
    )
    mobile_video = models.FileField(
        upload_to="footprint/marketing/banners/videos/mobile/",
        blank=True,
        null=True,
        help_text="Optional mobile video.",
    )
    video_poster = models.ImageField(
        upload_to="footprint/marketing/banners/posters/",
        blank=True,
        null=True,
        help_text="Poster image shown before video loads.",
    )

    placement = models.CharField(
        max_length=40,
        choices=Placement.choices,
        default=Placement.HOMEPAGE_HERO,
    )

    button_text = models.CharField(max_length=80, blank=True)
    button_url = models.CharField(max_length=255, blank=True)

    secondary_button_text = models.CharField(max_length=80, blank=True)
    secondary_button_url = models.CharField(max_length=255, blank=True)

    link_type = models.CharField(
        max_length=30,
        choices=LinkType.choices,
        default=LinkType.URL,
    )

    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="marketing_banners",
    )
    category = models.ForeignKey(
        "catalog.Category",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="marketing_banners",
    )
    collection = models.ForeignKey(
        "catalog.ProductCollection",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="marketing_banners",
    )

    coupon_code = models.CharField(max_length=80, blank=True)
    campaign_code = models.CharField(max_length=80, blank=True)

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Marketing Banner"
        verbose_name_plural = "Marketing Banners"
        ordering = ["placement", "sort_order", "-created_at"]
        indexes = [
            models.Index(fields=["placement"]),
            models.Index(fields=["link_type"]),
            models.Index(fields=["media_type"]),
            models.Index(fields=["is_promotion"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_placement_display()})"

    def get_target_url(self):
        if self.link_type == self.LinkType.PRODUCT and self.product:
            return self.product.get_absolute_url()

        if self.link_type == self.LinkType.CATEGORY and self.category:
            return self.category.get_absolute_url()

        if self.link_type == self.LinkType.COLLECTION and self.collection:
            return self.button_url or f"/shop/?collection={self.collection.slug}"

        if self.link_type == self.LinkType.COUPON and self.coupon_code:
            return self.button_url or f"/shop/?coupon={self.coupon_code}"

        if self.link_type == self.LinkType.CAMPAIGN and self.campaign_code:
            return self.button_url or f"/shop/?campaign={self.campaign_code}"

        if self.button_url:
            return self.button_url

        return reverse("marketing:banner_detail", kwargs={"pk": self.pk})


class PromoSection(LiveContentMixin):
    class Placement(models.TextChoices):
        HOMEPAGE = "homepage", "Homepage"
        SHOP = "shop", "Shop"
        PRODUCT_DETAIL = "product_detail", "Product Detail"

    title = models.CharField(max_length=160)
    subtitle = models.CharField(max_length=180, blank=True)
    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="footprint/marketing/promo-sections/",
        blank=True,
        null=True,
    )

    placement = models.CharField(
        max_length=40,
        choices=Placement.choices,
        default=Placement.HOMEPAGE,
    )

    products = models.ManyToManyField(
        "catalog.Product",
        blank=True,
        related_name="promo_sections",
    )
    categories = models.ManyToManyField(
        "catalog.Category",
        blank=True,
        related_name="promo_sections",
    )

    button_text = models.CharField(max_length=80, blank=True)
    button_url = models.CharField(max_length=255, blank=True)

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Promo Section"
        verbose_name_plural = "Promo Sections"
        ordering = ["placement", "sort_order", "-created_at"]
        indexes = [
            models.Index(fields=["placement"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_placement_display()})"

    def get_target_url(self):
        return self.button_url or "#"


class AdPlacement(models.Model):
    name = models.CharField(max_length=140)
    placement_key = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Ad Placement"
        verbose_name_plural = "Ad Placements"
        ordering = ["placement_key"]

    def __str__(self):
        return self.name


class CampaignBlock(LiveContentMixin):
    title = models.CharField(max_length=160)
    campaign_code = models.CharField(max_length=80, db_index=True)
    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="footprint/marketing/campaigns/",
        blank=True,
        null=True,
    )

    button_text = models.CharField(max_length=80, blank=True)
    button_url = models.CharField(max_length=255, blank=True)

    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Campaign Block"
        verbose_name_plural = "Campaign Blocks"
        ordering = ["sort_order", "-created_at"]
        indexes = [
            models.Index(fields=["campaign_code"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return self.title

    def get_target_url(self):
        if self.button_url:
            return self.button_url

        if self.campaign_code:
            return f"/shop/?campaign={self.campaign_code}"

        return "#"