from .models import PaymentEvent, PaymentIntent, PaymentTransaction


def get_recent_payment_intents(limit=30):
    return (
        PaymentIntent.objects.select_related("order", "created_by")
        .order_by("-created_at")[:limit]
    )


def get_payment_intent_by_number(intent_number):
    return (
        PaymentIntent.objects.select_related("order", "created_by")
        .prefetch_related("transactions", "events")
        .filter(intent_number=intent_number)
        .first()
    )


def get_payment_intent_for_order(order):
    return (
        PaymentIntent.objects.select_related("order", "created_by")
        .filter(order=order)
        .first()
    )


def get_transactions_for_intent(intent):
    return (
        PaymentTransaction.objects.select_related("intent", "order", "created_by")
        .filter(intent=intent)
        .order_by("-created_at")
    )


def get_payment_events_for_intent(intent):
    return (
        PaymentEvent.objects.select_related("intent", "order", "created_by")
        .filter(intent=intent)
        .order_by("-created_at")
    )


def get_payments_by_status(status):
    return (
        PaymentIntent.objects.select_related("order")
        .filter(status=status)
        .order_by("-created_at")
    )


def get_pending_cod_payments():
    return (
        PaymentIntent.objects.select_related("order")
        .filter(
            gateway=PaymentIntent.Gateway.COD,
            status__in=[
                PaymentIntent.Status.PENDING,
                PaymentIntent.Status.PROCESSING,
            ],
            order__payment_status__in=[
                "unpaid",
                "pending",
            ],
        )
        .order_by("-created_at")
    )