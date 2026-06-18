import logging
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from notifications.services import notify_payment_failed, notify_payment_succeeded
from orders.models import Order

from .models import PaymentEvent, PaymentIntent, PaymentTransaction


logger = logging.getLogger(__name__)


def clean_user(user):
    if user is not None and not getattr(user, "is_authenticated", False):
        return None
    return user


def money(value):
    if value is None:
        value = Decimal("0.00")

    if not isinstance(value, Decimal):
        value = Decimal(str(value))

    return value.quantize(Decimal("0.01"))


def safe_notify_payment_succeeded(order, intent, user=None):
    try:
        notify_payment_succeeded(
            order=order,
            payment_intent=intent,
            user=user,
        )
    except Exception as error:
        logger.exception(
            "Payment succeeded notification failed for %s: %s",
            order.order_number,
            error,
        )


def safe_notify_payment_failed(order, intent, user=None, error_message=""):
    try:
        notify_payment_failed(
            order=order,
            payment_intent=intent,
            user=user,
            error_message=error_message,
        )
    except Exception as error:
        logger.exception(
            "Payment failed notification failed for %s: %s",
            order.order_number,
            error,
        )


def generate_intent_number():
    today = timezone.now().strftime("%Y%m%d")
    prefix = f"PAY-{today}"

    last_intent = (
        PaymentIntent.objects.filter(intent_number__startswith=prefix)
        .order_by("-id")
        .first()
    )

    if not last_intent:
        return f"{prefix}-000001"

    try:
        last_serial = int(last_intent.intent_number.split("-")[-1])
    except (TypeError, ValueError):
        last_serial = 0

    return f"{prefix}-{last_serial + 1:06d}"


def generate_transaction_number():
    today = timezone.now().strftime("%Y%m%d")
    prefix = f"TXN-{today}"

    last_transaction = (
        PaymentTransaction.objects.filter(transaction_number__startswith=prefix)
        .order_by("-id")
        .first()
    )

    if not last_transaction:
        return f"{prefix}-000001"

    try:
        last_serial = int(last_transaction.transaction_number.split("-")[-1])
    except (TypeError, ValueError):
        last_serial = 0

    return f"{prefix}-{last_serial + 1:06d}"


@transaction.atomic
def get_or_create_payment_intent(order, gateway="cod", user=None):
    user = clean_user(user)

    intent = PaymentIntent.objects.select_for_update().filter(order=order).first()

    if intent:
        return intent

    intent = PaymentIntent.objects.create(
        order=order,
        intent_number=generate_intent_number(),
        gateway=gateway,
        status=PaymentIntent.Status.PENDING,
        amount=money(order.total),
        currency="BDT",
        idempotency_key=f"{gateway}-{order.order_number}",
        created_by=user,
    )

    create_payment_event(
        intent=intent,
        event_type="intent_created",
        message=f"Payment intent created with gateway {gateway}.",
        metadata={
            "gateway": gateway,
            "order_number": order.order_number,
        },
        user=user,
    )

    return intent


def create_payment_event(intent, event_type, message="", metadata=None, user=None):
    user = clean_user(user)

    if metadata is None:
        metadata = {}

    return PaymentEvent.objects.create(
        intent=intent,
        order=intent.order,
        event_type=event_type,
        message=message or "",
        metadata=metadata,
        created_by=user,
    )


def create_payment_transaction(
    intent,
    transaction_type,
    status,
    amount=None,
    gateway_reference="",
    provider_transaction_id="",
    raw_payload=None,
    note="",
    user=None,
):
    user = clean_user(user)

    if raw_payload is None:
        raw_payload = {}

    if amount is None:
        amount = intent.amount

    return PaymentTransaction.objects.create(
        intent=intent,
        order=intent.order,
        transaction_number=generate_transaction_number(),
        transaction_type=transaction_type,
        status=status,
        amount=money(amount),
        currency=intent.currency,
        gateway_reference=gateway_reference or "",
        provider_transaction_id=provider_transaction_id or "",
        raw_payload=raw_payload,
        note=note or "",
        created_by=user,
    )


@transaction.atomic
def mark_payment_succeeded(
    intent,
    user=None,
    gateway_reference="",
    provider_transaction_id="",
    raw_payload=None,
    note="",
):
    user = clean_user(user)

    intent = (
        PaymentIntent.objects.select_for_update()
        .select_related("order")
        .get(pk=intent.pk)
    )
    order = Order.objects.select_for_update().get(pk=intent.order_id)

    if intent.status == PaymentIntent.Status.SUCCEEDED:
        create_payment_event(
            intent=intent,
            event_type="duplicate_success_ignored",
            message="Payment success was already processed. Duplicate call ignored.",
            metadata={
                "gateway_reference": gateway_reference,
                "provider_transaction_id": provider_transaction_id,
            },
            user=user,
        )
        return intent

    intent.status = PaymentIntent.Status.SUCCEEDED
    intent.paid_at = timezone.now()
    intent.error_message = ""

    if gateway_reference:
        intent.gateway_reference = gateway_reference

    if raw_payload is not None:
        intent.raw_response = raw_payload

    intent.save(
        update_fields=[
            "status",
            "paid_at",
            "error_message",
            "gateway_reference",
            "raw_response",
            "updated_at",
        ]
    )

    order.payment_status = Order.PaymentStatus.PAID

    if order.status == Order.Status.PENDING:
        order.status = Order.Status.CONFIRMED
        order.confirmed_at = timezone.now()
        order.save(
            update_fields=[
                "payment_status",
                "status",
                "confirmed_at",
                "updated_at",
            ]
        )
    else:
        order.save(update_fields=["payment_status", "updated_at"])

    transaction_type = (
        PaymentTransaction.TransactionType.MANUAL_UPDATE
        if intent.gateway in [PaymentIntent.Gateway.COD, PaymentIntent.Gateway.MANUAL]
        else PaymentTransaction.TransactionType.PAYMENT
    )

    create_payment_transaction(
        intent=intent,
        transaction_type=transaction_type,
        status=PaymentTransaction.Status.SUCCEEDED,
        amount=intent.amount,
        gateway_reference=gateway_reference,
        provider_transaction_id=provider_transaction_id,
        raw_payload=raw_payload or {},
        note=note or "Payment marked as succeeded.",
        user=user,
    )

    create_payment_event(
        intent=intent,
        event_type="payment_succeeded",
        message=note or "Payment succeeded.",
        metadata={
            "gateway": intent.gateway,
            "gateway_reference": gateway_reference,
            "provider_transaction_id": provider_transaction_id,
        },
        user=user,
    )

    transaction.on_commit(
        lambda order_id=order.pk, intent_id=intent.pk, user_obj=user: safe_notify_payment_succeeded(
            Order.objects.get(pk=order_id),
            PaymentIntent.objects.get(pk=intent_id),
            user=user_obj,
        )
    )

    return intent


@transaction.atomic
def mark_payment_failed(intent, user=None, raw_payload=None, error_message=""):
    user = clean_user(user)

    intent = (
        PaymentIntent.objects.select_for_update()
        .select_related("order")
        .get(pk=intent.pk)
    )
    order = Order.objects.select_for_update().get(pk=intent.order_id)

    if intent.status == PaymentIntent.Status.SUCCEEDED:
        create_payment_event(
            intent=intent,
            event_type="failed_after_success_ignored",
            message="Payment is already succeeded. Failed update ignored.",
            metadata=raw_payload or {},
            user=user,
        )
        return intent

    intent.status = PaymentIntent.Status.FAILED
    intent.error_message = error_message or "Payment failed."

    if raw_payload is not None:
        intent.raw_response = raw_payload

    intent.save(
        update_fields=[
            "status",
            "error_message",
            "raw_response",
            "updated_at",
        ]
    )

    order.payment_status = Order.PaymentStatus.FAILED
    order.save(update_fields=["payment_status", "updated_at"])

    create_payment_transaction(
        intent=intent,
        transaction_type=PaymentTransaction.TransactionType.PAYMENT,
        status=PaymentTransaction.Status.FAILED,
        amount=intent.amount,
        raw_payload=raw_payload or {},
        note=error_message or "Payment failed.",
        user=user,
    )

    create_payment_event(
        intent=intent,
        event_type="payment_failed",
        message=error_message or "Payment failed.",
        metadata=raw_payload or {},
        user=user,
    )

    transaction.on_commit(
        lambda order_id=order.pk, intent_id=intent.pk, user_obj=user, err=error_message: safe_notify_payment_failed(
            Order.objects.get(pk=order_id),
            PaymentIntent.objects.get(pk=intent_id),
            user=user_obj,
            error_message=err or "Payment failed.",
        )
    )

    return intent


@transaction.atomic
def cancel_payment_intent(intent, user=None, reason=""):
    user = clean_user(user)

    intent = (
        PaymentIntent.objects.select_for_update()
        .select_related("order")
        .get(pk=intent.pk)
    )
    order = Order.objects.select_for_update().get(pk=intent.order_id)

    if intent.status == PaymentIntent.Status.SUCCEEDED:
        raise ValidationError("Succeeded payment cannot be cancelled from this flow.")

    if intent.status == PaymentIntent.Status.CANCELLED:
        create_payment_event(
            intent=intent,
            event_type="duplicate_cancel_ignored",
            message="Payment intent was already cancelled.",
            metadata={},
            user=user,
        )
        return intent

    intent.status = PaymentIntent.Status.CANCELLED
    intent.cancelled_at = timezone.now()
    intent.error_message = reason or "Payment cancelled."

    intent.save(
        update_fields=[
            "status",
            "cancelled_at",
            "error_message",
            "updated_at",
        ]
    )

    order.payment_status = Order.PaymentStatus.FAILED
    order.save(update_fields=["payment_status", "updated_at"])

    create_payment_transaction(
        intent=intent,
        transaction_type=PaymentTransaction.TransactionType.MANUAL_UPDATE,
        status=PaymentTransaction.Status.CANCELLED,
        amount=intent.amount,
        note=reason or "Payment intent cancelled.",
        user=user,
    )

    create_payment_event(
        intent=intent,
        event_type="payment_cancelled",
        message=reason or "Payment intent cancelled.",
        metadata={},
        user=user,
    )

    return intent


def mark_cod_collected(order, user=None, note=""):
    if order.payment_method != Order.PaymentMethod.COD:
        raise ValidationError("This order is not a COD order.")

    intent = get_or_create_payment_intent(
        order=order,
        gateway=PaymentIntent.Gateway.COD,
        user=user,
    )

    return mark_payment_succeeded(
        intent=intent,
        user=user,
        gateway_reference=f"COD-{order.order_number}",
        provider_transaction_id="",
        raw_payload={
            "source": "manual_cod_collection",
            "order_number": order.order_number,
        },
        note=note or "COD payment collected manually.",
    )


def initiate_online_payment(order, gateway, user=None):
    supported_future_gateways = [
        PaymentIntent.Gateway.BKASH,
        PaymentIntent.Gateway.NAGAD,
        PaymentIntent.Gateway.SSLCOMMERZ,
        PaymentIntent.Gateway.CARD,
    ]

    if gateway not in supported_future_gateways:
        raise ValidationError("Unsupported online payment gateway.")

    intent = get_or_create_payment_intent(
        order=order,
        gateway=gateway,
        user=user,
    )

    intent.status = PaymentIntent.Status.PROCESSING
    intent.raw_request = {
        "message": "Gateway integration is not implemented yet.",
        "gateway": gateway,
        "order_number": order.order_number,
    }
    intent.save(update_fields=["status", "raw_request", "updated_at"])

    create_payment_event(
        intent=intent,
        event_type="online_payment_placeholder",
        message=f"{gateway} payment initiation placeholder created.",
        metadata={
            "gateway": gateway,
            "order_number": order.order_number,
        },
        user=user,
    )

    return {
        "intent": intent,
        "checkout_url": "",
        "message": f"{gateway} integration will be implemented later.",
    }


def handle_gateway_callback(gateway, payload):
    if payload is None:
        payload = {}

    intent_number = payload.get("intent_number")
    idempotency_key = payload.get("idempotency_key")
    provider_transaction_id = payload.get("provider_transaction_id", "")

    intent = None

    if intent_number:
        intent = PaymentIntent.objects.filter(intent_number=intent_number).first()

    if intent is None and idempotency_key:
        intent = PaymentIntent.objects.filter(idempotency_key=idempotency_key).first()

    if intent is None:
        raise ValidationError("Payment intent not found for callback.")

    create_payment_event(
        intent=intent,
        event_type="gateway_callback_received",
        message=f"{gateway} callback received.",
        metadata=payload,
        user=None,
    )

    callback_status = payload.get("status")

    if callback_status in ["success", "succeeded", "paid"]:
        return mark_payment_succeeded(
            intent=intent,
            gateway_reference=payload.get("gateway_reference", ""),
            provider_transaction_id=provider_transaction_id,
            raw_payload=payload,
            note=f"{gateway} callback marked payment succeeded.",
        )

    if callback_status in ["failed", "fail"]:
        return mark_payment_failed(
            intent=intent,
            raw_payload=payload,
            error_message=f"{gateway} callback marked payment failed.",
        )

    if callback_status in ["cancelled", "canceled"]:
        return cancel_payment_intent(
            intent=intent,
            reason=f"{gateway} callback marked payment cancelled.",
        )

    create_payment_transaction(
        intent=intent,
        transaction_type=PaymentTransaction.TransactionType.CALLBACK,
        status=PaymentTransaction.Status.PENDING,
        amount=intent.amount,
        provider_transaction_id=provider_transaction_id,
        raw_payload=payload,
        note="Callback received but no final status applied.",
        user=None,
    )

    return intent