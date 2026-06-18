from .models import PolicyPage


def get_published_policies():
    return (
        PolicyPage.objects.filter(
            is_active=True,
            status=PolicyPage.Status.PUBLISHED,
        )
        .prefetch_related("sections")
        .order_by("sort_order", "title")
    )


def get_policy_by_slug(slug):
    if not slug:
        return None

    return (
        PolicyPage.objects.filter(
            slug=slug,
            is_active=True,
            status=PolicyPage.Status.PUBLISHED,
        )
        .prefetch_related("sections")
        .first()
    )


def get_policy_links():
    return get_published_policies()