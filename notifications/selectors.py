from .models import NotificationLog, NotificationTemplate


def get_active_template(key, channel):
    if not key or not channel:
        return None

    return (
        NotificationTemplate.objects.filter(
            key=key,
            channel=channel,
            is_active=True,
        )
        .order_by("-updated_at")
        .first()
    )


def get_recent_notification_logs(limit=50):
    return (
        NotificationLog.objects.select_related(
            "template",
            "order",
            "payment_intent",
            "user",
        )
        .order_by("-created_at")[:limit]
    )


def get_failed_notification_logs(limit=50):
    return (
        NotificationLog.objects.select_related(
            "template",
            "order",
            "payment_intent",
            "user",
        )
        .filter(status="failed")
        .order_by("-created_at")[:limit]
    )


def get_logs_for_order(order):
    return (
        NotificationLog.objects.select_related(
            "template",
            "payment_intent",
            "user",
        )
        .filter(order=order)
        .order_by("-created_at")
    )


def get_logs_for_payment_intent(payment_intent):
    return (
        NotificationLog.objects.select_related(
            "template",
            "order",
            "user",
        )
        .filter(payment_intent=payment_intent)
        .order_by("-created_at")
    )


def get_logs_by_status(status):
    return (
        NotificationLog.objects.select_related(
            "template",
            "order",
            "payment_intent",
            "user",
        )
        .filter(status=status)
        .order_by("-created_at")
    )