import logging

from django.conf import settings
from django.core.mail import send_mail

from .models import ContactMessage


logger = logging.getLogger(__name__)


def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")

    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR")


def clean_user(user):
    if user is not None and getattr(user, "is_authenticated", False):
        return user

    return None


def create_contact_message(data, request=None):
    user = clean_user(getattr(request, "user", None)) if request else None

    message = ContactMessage.objects.create(
        full_name=data.get("full_name", "").strip(),
        email=data.get("email", "").strip().lower(),
        phone=data.get("phone", "").strip(),
        inquiry_type=data.get("inquiry_type") or ContactMessage.InquiryType.OTHER,
        subject=data.get("subject", "").strip(),
        message=data.get("message", "").strip(),
        user=user,
        ip_address=get_client_ip(request) if request else None,
        user_agent=request.META.get("HTTP_USER_AGENT", "") if request else "",
    )

    notify_admin_contact_message(message)

    return message


def get_admin_contact_email():
    return (
        getattr(settings, "BUNIADI_ADMIN_NOTIFICATION_EMAIL", "")
        or getattr(settings, "EMAIL_HOST_USER", "")
        or getattr(settings, "DEFAULT_FROM_EMAIL", "")
    )


def notify_admin_contact_message(message):
    recipient = get_admin_contact_email()

    if not recipient:
        return False

    subject = f"New contact message: {message.subject}"

    body = f"""
New contact message received.

Name: {message.full_name}
Email: {message.email}
Phone: {message.phone}
Inquiry Type: {message.get_inquiry_type_display()}
Subject: {message.subject}

Message:
{message.message}

Admin panel থেকে message টি review করুন.
""".strip()

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", ""),
            recipient_list=[recipient],
            fail_silently=False,
        )
        return True
    except Exception as error:
        logger.exception("Contact admin email failed: %s", error)
        return False