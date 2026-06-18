from .models import ContactFAQ, ContactMessage, ContactProfile


def get_active_contact_profile():
    return (
        ContactProfile.objects.filter(is_active=True)
        .order_by("-updated_at")
        .first()
    )


def get_active_contact_faqs():
    return ContactFAQ.objects.filter(is_active=True).order_by("sort_order", "id")


def get_recent_contact_messages(limit=50):
    return ContactMessage.objects.order_by("-created_at")[:limit]


def get_contact_messages_by_status(status):
    return ContactMessage.objects.filter(status=status).order_by("-created_at")