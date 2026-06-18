from decimal import Decimal

from .models import AuditLog, FeatureFlag, SiteSetting


DEFAULT_FEATURE_FLAGS = [
    {
        "key": "guest_checkout",
        "name": "Guest Checkout",
        "description": "Allow customers to place orders without creating an account.",
        "is_enabled": True,
    },
    {
        "key": "wishlist",
        "name": "Wishlist",
        "description": "Allow customers to save products to wishlist.",
        "is_enabled": True,
    },
    {
        "key": "reviews",
        "name": "Reviews",
        "description": "Allow customers to submit product reviews.",
        "is_enabled": True,
    },
    {
        "key": "cash_on_delivery",
        "name": "Cash On Delivery",
        "description": "Allow customers to pay after receiving the product.",
        "is_enabled": True,
    },
    {
        "key": "bkash_payment",
        "name": "bKash Payment",
        "description": "Enable bKash payment option.",
        "is_enabled": False,
    },
    {
        "key": "nagad_payment",
        "name": "Nagad Payment",
        "description": "Enable Nagad payment option.",
        "is_enabled": False,
    },
    {
        "key": "free_delivery_campaign",
        "name": "Free Delivery Campaign",
        "description": "Enable free delivery promotional campaign.",
        "is_enabled": False,
    },
]


def get_site_setting():
    """
    Return active SiteSetting.

    If no SiteSetting exists, create a default active one.
    This keeps templates/views safe from None errors.
    """
    setting = SiteSetting.objects.filter(is_active=True).order_by("-updated_at").first()

    if setting:
        return setting

    return SiteSetting.objects.create(
        store_name="Buniadi",
        store_tagline="Premium handcrafted jute pieces for natural living.",
        currency_code="BDT",
        currency_symbol="tk",
        support_email="",
        support_phone="",
        whatsapp_number="",
        default_delivery_fee=Decimal("0.00"),
        free_delivery_enabled=False,
        minimum_order_amount=Decimal("0.00"),
        maintenance_mode=False,
        is_active=True,
    )


def seed_default_feature_flags():
    """
    Create default feature flags if they do not already exist.
    Safe to call multiple times.
    """
    created_count = 0

    for flag in DEFAULT_FEATURE_FLAGS:
        _, created = FeatureFlag.objects.get_or_create(
            key=flag["key"],
            defaults={
                "name": flag["name"],
                "description": flag["description"],
                "is_enabled": flag["is_enabled"],
            },
        )

        if created:
            created_count += 1

    return created_count


def is_feature_enabled(key, default=False):
    """
    Check if a feature flag is enabled.

    Usage:
        is_feature_enabled("wishlist")
        is_feature_enabled("bkash_payment", default=False)
    """
    if not key:
        return default

    flag = FeatureFlag.objects.filter(key=key).only("is_enabled").first()

    if flag is None:
        return default

    return flag.is_enabled


def create_audit_log(
    user,
    action,
    message,
    model_name="",
    object_id="",
    ip_address=None,
    metadata=None,
):
    """
    Create an audit log entry.

    Usage:
        create_audit_log(
            user=request.user,
            action="login",
            message="User logged in successfully",
            ip_address=get_client_ip(request),
        )
    """
    if metadata is None:
        metadata = {}

    if user is not None and not getattr(user, "is_authenticated", False):
        user = None

    return AuditLog.objects.create(
        user=user,
        action=action,
        model_name=model_name or "",
        object_id=str(object_id) if object_id else "",
        message=message,
        ip_address=ip_address,
        metadata=metadata,
    )


def get_client_ip(request):
    """
    Get client IP from request.

    Works with normal Django request and proxy headers.
    """
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")

    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR")