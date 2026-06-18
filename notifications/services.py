import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template import Context, Template
from django.utils import timezone
from django.utils.html import strip_tags

from .models import (
    NotificationChannel,
    NotificationLog,
    NotificationStatus,
)
from .selectors import get_active_template


logger = logging.getLogger(__name__)


def render_text(template_text, context_data):
    if not template_text:
        return ""

    template = Template(template_text)
    context = Context(context_data or {})
    return template.render(context).strip()


def get_default_sender_email():
    return getattr(settings, "DEFAULT_FROM_EMAIL", "")


def get_admin_notification_recipient():
    return (
        getattr(settings, "BUNIADI_ADMIN_NOTIFICATION_EMAIL", "")
        or getattr(settings, "EMAIL_HOST_USER", "")
        or getattr(settings, "DEFAULT_FROM_EMAIL", "")
    )


def create_notification_log(
    key,
    channel,
    recipient="",
    subject="",
    message="",
    status=NotificationStatus.PENDING,
    template=None,
    order=None,
    payment_intent=None,
    user=None,
    metadata=None,
    error_message="",
):
    if user is not None and not getattr(user, "is_authenticated", False):
        user = None

    return NotificationLog.objects.create(
        template=template,
        key=key or "",
        channel=channel,
        recipient=recipient or "",
        subject=subject or "",
        message=message or "",
        status=status,
        error_message=error_message or "",
        order=order,
        payment_intent=payment_intent,
        user=user,
        metadata=metadata or {},
        sent_at=timezone.now() if status == NotificationStatus.SENT else None,
    )


def mark_log_sent(log):
    log.status = NotificationStatus.SENT
    log.sent_at = timezone.now()
    log.error_message = ""
    log.save(update_fields=["status", "sent_at", "error_message"])
    return log


def mark_log_failed(log, error_message):
    log.status = NotificationStatus.FAILED
    log.error_message = str(error_message or "Notification failed.")
    log.save(update_fields=["status", "error_message"])
    return log


def mark_log_skipped(log, message):
    log.status = NotificationStatus.SKIPPED
    log.error_message = message or "Notification skipped."
    log.save(update_fields=["status", "error_message"])
    return log


def build_buniadi_email_html(
    title,
    subtitle="",
    greeting="",
    main_message="",
    summary_rows=None,
    note="",
    cta_text="",
    cta_url="",
):
    summary_rows = summary_rows or []

    rows_html = ""

    for label, value in summary_rows:
        rows_html += f"""
            <tr>
                <td style="padding:10px 0;color:#7a6a58;font-size:14px;border-bottom:1px solid #eadfce;">
                    {label}
                </td>
                <td style="padding:10px 0;color:#2f2a24;font-size:14px;font-weight:700;text-align:right;border-bottom:1px solid #eadfce;">
                    {value}
                </td>
            </tr>
        """

    summary_html = ""

    if rows_html:
        summary_html = f"""
            <table role="presentation" width="100%" cellspacing="0" cellpadding="0"
                   style="margin:24px 0;border-collapse:collapse;background:#fff8ed;border:1px solid #eadfce;border-radius:14px;overflow:hidden;">
                <tbody>
                    <tr>
                        <td style="padding:16px 20px;">
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0"
                                   style="border-collapse:collapse;">
                                {rows_html}
                            </table>
                        </td>
                    </tr>
                </tbody>
            </table>
        """

    cta_html = ""

    if cta_text and cta_url:
        cta_html = f"""
            <div style="margin:28px 0 4px;">
                <a href="{cta_url}"
                   style="display:inline-block;background:#405545;color:#ffffff;text-decoration:none;padding:13px 22px;border-radius:999px;font-size:14px;font-weight:700;">
                    {cta_text}
                </a>
            </div>
        """

    note_html = ""

    if note:
        note_html = f"""
            <p style="margin:22px 0 0;font-size:14px;line-height:1.7;color:#7a6a58;">
                {note}
            </p>
        """

    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
</head>
<body style="margin:0;padding:0;background:#f4efe6;font-family:Arial,Helvetica,sans-serif;color:#2f2a24;">
    <div style="width:100%;background:#f4efe6;padding:34px 0;">
        <div style="max-width:620px;margin:0 auto;padding:0 16px;">
            <div style="background:#405545;color:#ffffff;padding:28px 32px;border-radius:18px 18px 0 0;">
                <div style="font-size:28px;font-weight:800;letter-spacing:1px;line-height:1;">
                    Buniadi
                </div>
                <p style="margin:10px 0 0;font-size:14px;line-height:1.6;color:#f7efe3;">
                    Premium handcrafted jute pieces for natural living.
                </p>
            </div>

            <div style="background:#fffaf3;padding:34px 32px;border-left:1px solid #e5d8c7;border-right:1px solid #e5d8c7;">
                <h1 style="margin:0 0 10px;font-size:24px;line-height:1.35;color:#2f2a24;">
                    {title}
                </h1>

                {f'<p style="margin:0 0 22px;font-size:15px;line-height:1.7;color:#7a6a58;">{subtitle}</p>' if subtitle else ''}

                {f'<p style="margin:0 0 18px;font-size:16px;line-height:1.7;color:#554b40;">{greeting}</p>' if greeting else ''}

                <div style="font-size:16px;line-height:1.75;color:#554b40;">
                    {main_message}
                </div>

                {summary_html}

                {cta_html}

                {note_html}
            </div>

            <div style="background:#fbf7ef;border:1px solid #e5d8c7;border-top:0;padding:24px 32px;border-radius:0 0 18px 18px;">
                <p style="margin:0 0 6px;font-size:14px;color:#7a6a58;">
                    Thanks,
                </p>
                <p style="margin:0;font-size:15px;font-weight:700;color:#405545;">
                    The Buniadi Team
                </p>
            </div>

            <p style="text-align:center;margin:22px 0 0;font-size:12px;line-height:1.6;color:#8c8175;">
                This is an automated email. Please do not reply.
            </p>
        </div>
    </div>
</body>
</html>
"""


def send_email_notification(log):
    if not log.recipient:
        raise ValueError("Email recipient is required.")

    html_message = log.message or ""
    plain_message = strip_tags(html_message) or html_message

    email = EmailMultiAlternatives(
        subject=log.subject or "",
        body=plain_message,
        from_email=get_default_sender_email(),
        to=[log.recipient],
    )

    email.attach_alternative(html_message, "text/html")
    email.send(fail_silently=False)

    return mark_log_sent(log)


def send_sms_notification(log):
    enabled = getattr(settings, "NOTIFICATIONS_SMS_ENABLED", False)

    if not enabled:
        return mark_log_skipped(log, "SMS provider is not enabled.")

    # Future SMS provider API call will go here.
    return mark_log_sent(log)


def send_whatsapp_notification(log):
    enabled = getattr(settings, "NOTIFICATIONS_WHATSAPP_ENABLED", False)

    if not enabled:
        return mark_log_skipped(log, "WhatsApp provider is not enabled.")

    # Future WhatsApp provider API call will go here.
    return mark_log_sent(log)


def send_admin_notification(log):
    return mark_log_sent(log)


def dispatch_notification_log(log):
    try:
        if log.channel == NotificationChannel.EMAIL:
            return send_email_notification(log)

        if log.channel == NotificationChannel.SMS:
            return send_sms_notification(log)

        if log.channel == NotificationChannel.WHATSAPP:
            return send_whatsapp_notification(log)

        if log.channel == NotificationChannel.ADMIN:
            return send_admin_notification(log)

        return mark_log_failed(log, "Unsupported notification channel.")

    except Exception as error:
        logger.exception("Notification failed: %s", error)
        return mark_log_failed(log, error)


def send_notification(
    key,
    channel=NotificationChannel.EMAIL,
    recipient="",
    context=None,
    order=None,
    payment_intent=None,
    user=None,
    metadata=None,
    fallback_subject="",
    fallback_message="",
):
    context = context or {}
    metadata = metadata or {}

    template = get_active_template(key, channel)

    if template:
        subject = render_text(template.subject, context)
        message = render_text(template.body, context)
    else:
        subject = render_text(fallback_subject, context)
        message = render_text(fallback_message, context)

    if not message:
        return create_notification_log(
            key=key,
            channel=channel,
            recipient=recipient,
            subject=subject,
            message="",
            status=NotificationStatus.SKIPPED,
            template=template,
            order=order,
            payment_intent=payment_intent,
            user=user,
            metadata=metadata,
            error_message="No active template or fallback message found.",
        )

    log = create_notification_log(
        key=key,
        channel=channel,
        recipient=recipient,
        subject=subject,
        message=message,
        status=NotificationStatus.PENDING,
        template=template,
        order=order,
        payment_intent=payment_intent,
        user=user,
        metadata=metadata,
    )

    return dispatch_notification_log(log)


def build_order_context(order):
    return {
        "order_number": order.order_number,
        "customer_name": order.customer_name,
        "customer_email": order.customer_email,
        "customer_phone": order.customer_phone,
        "status": order.status,
        "payment_method": order.get_payment_method_display()
        if hasattr(order, "get_payment_method_display")
        else order.payment_method,
        "payment_status": order.get_payment_status_display()
        if hasattr(order, "get_payment_status_display")
        else order.payment_status,
        "subtotal": order.subtotal,
        "delivery_fee": order.delivery_fee,
        "total_discount": order.total_discount,
        "total": order.total,
    }


def notify_order_placed(order, user=None):
    context = build_order_context(order)

    if order.customer_email:
        html = build_buniadi_email_html(
            title="Your order has been placed",
            subtitle="Thank you for shopping with Buniadi.",
            greeting=f"Hi {order.customer_name},",
            main_message=(
                f"Your order <strong>{order.order_number}</strong> has been placed successfully. "
                "We will contact you soon to confirm your order."
            ),
            summary_rows=[
                ("Order Number", order.order_number),
                ("Subtotal", f"৳{order.subtotal}"),
                ("Delivery Fee", f"৳{order.delivery_fee}"),
                ("Total Discount", f"-৳{order.total_discount}"),
                ("Total Payable", f"৳{order.total}"),
                ("Payment Method", context["payment_method"]),
                ("Payment Status", context["payment_status"]),
            ],
            note="Stock reservation and order processing will begin from our team shortly.",
        )

        send_notification(
            key="order_placed_customer",
            channel=NotificationChannel.EMAIL,
            recipient=order.customer_email,
            context=context,
            order=order,
            user=user,
            fallback_subject=f"Your Buniadi order {order.order_number} has been placed",
            fallback_message=html,
        )

    if order.customer_phone:
        send_notification(
            key="order_placed_customer_sms",
            channel=NotificationChannel.SMS,
            recipient=order.customer_phone,
            context=context,
            order=order,
            user=user,
            fallback_message=(
                f"Buniadi: Your order {order.order_number} has been placed. "
                f"Total ৳{order.total}."
            ),
        )

        send_notification(
            key="order_placed_customer_whatsapp",
            channel=NotificationChannel.WHATSAPP,
            recipient=order.customer_phone,
            context=context,
            order=order,
            user=user,
            fallback_message=(
                f"Hi {order.customer_name}, your Buniadi order {order.order_number} "
                f"has been placed successfully. Total: ৳{order.total}."
            ),
        )

    admin_html = build_buniadi_email_html(
        title="New order received",
        subtitle="A new order has been placed on Buniadi.",
        main_message=(
            f"Order <strong>{order.order_number}</strong> has been received. "
            "Please review it from the admin panel."
        ),
        summary_rows=[
            ("Order Number", order.order_number),
            ("Customer", order.customer_name),
            ("Phone", order.customer_phone),
            ("Email", order.customer_email or "-"),
            ("Total", f"৳{order.total}"),
            ("Payment Method", context["payment_method"]),
        ],
    )

    send_notification(
        key="order_placed_admin",
        channel=NotificationChannel.ADMIN,
        recipient=get_admin_notification_recipient(),
        context=context,
        order=order,
        user=user,
        fallback_subject=f"New order received: {order.order_number}",
        fallback_message=admin_html,
    )


def notify_order_status_changed(order, old_status="", new_status="", user=None):
    context = build_order_context(order)
    context["old_status"] = old_status
    context["new_status"] = new_status or order.status

    readable_status = order.get_status_display() if hasattr(order, "get_status_display") else context["new_status"]
    key = f"order_status_{context['new_status']}"

    title_map = {
        "confirmed": "Your order is confirmed",
        "processing": "Your order is now processing",
        "packed": "Your order has been packed",
        "shipped": "Your order has been shipped",
        "delivered": "Your order has been delivered",
        "cancelled": "Your order has been cancelled",
        "returned": "Your order has been returned",
        "pending": "Your order is pending",
    }

    note_map = {
        "confirmed": "We are preparing your handcrafted Buniadi product for delivery.",
        "processing": "Our team is preparing your item with care.",
        "packed": "Your package is ready for shipment.",
        "shipped": "Please keep your phone available for delivery communication.",
        "delivered": "We hope you love your handcrafted Buniadi product.",
        "cancelled": "If this was unexpected, please contact Buniadi support.",
        "returned": "Your return status has been updated.",
        "pending": "We will review and confirm your order soon.",
    }

    title = title_map.get(context["new_status"], "Your order status has been updated")
    note = note_map.get(context["new_status"], "Thank you for shopping with Buniadi.")

    if order.customer_email:
        html = build_buniadi_email_html(
            title=title,
            subtitle=f"Order {order.order_number}",
            greeting=f"Hi {order.customer_name},",
            main_message=(
                f"Your order <strong>{order.order_number}</strong> status is now "
                f"<strong>{readable_status}</strong>."
            ),
            summary_rows=[
                ("Order Number", order.order_number),
                ("Current Status", readable_status),
                ("Total Payable", f"৳{order.total}"),
                ("Payment Method", context["payment_method"]),
                ("Payment Status", context["payment_status"]),
            ],
            note=note,
        )

        send_notification(
            key=key,
            channel=NotificationChannel.EMAIL,
            recipient=order.customer_email,
            context=context,
            order=order,
            user=user,
            fallback_subject=f"Your Buniadi order {order.order_number} status updated",
            fallback_message=html,
        )

    if order.customer_phone:
        send_notification(
            key=f"{key}_sms",
            channel=NotificationChannel.SMS,
            recipient=order.customer_phone,
            context=context,
            order=order,
            user=user,
            fallback_message=(
                f"Buniadi: Your order {order.order_number} status is now {readable_status}."
            ),
        )

        send_notification(
            key=f"{key}_whatsapp",
            channel=NotificationChannel.WHATSAPP,
            recipient=order.customer_phone,
            context=context,
            order=order,
            user=user,
            fallback_message=(
                f"Hi {order.customer_name}, your Buniadi order {order.order_number} "
                f"status is now {readable_status}."
            ),
        )


def notify_payment_succeeded(order, payment_intent=None, user=None):
    context = build_order_context(order)

    if payment_intent:
        context["payment_intent_number"] = payment_intent.intent_number
        context["gateway"] = payment_intent.gateway

    if order.customer_email:
        html = build_buniadi_email_html(
            title="Payment received",
            subtitle=f"Order {order.order_number}",
            greeting=f"Hi {order.customer_name},",
            main_message=(
                f"We have received your payment for order "
                f"<strong>{order.order_number}</strong>."
            ),
            summary_rows=[
                ("Order Number", order.order_number),
                ("Paid Amount", f"৳{order.total}"),
                ("Payment Method", context["payment_method"]),
                ("Payment Status", "Paid"),
            ],
            note="Thank you for completing your payment.",
        )

        send_notification(
            key="payment_succeeded",
            channel=NotificationChannel.EMAIL,
            recipient=order.customer_email,
            context=context,
            order=order,
            payment_intent=payment_intent,
            user=user,
            fallback_subject=f"Payment received for Buniadi order {order.order_number}",
            fallback_message=html,
        )


def notify_payment_failed(order, payment_intent=None, user=None, error_message=""):
    context = build_order_context(order)
    context["error_message"] = error_message

    if payment_intent:
        context["payment_intent_number"] = payment_intent.intent_number
        context["gateway"] = payment_intent.gateway

    if order.customer_email:
        html = build_buniadi_email_html(
            title="Payment issue detected",
            subtitle=f"Order {order.order_number}",
            greeting=f"Hi {order.customer_name},",
            main_message=(
                f"We could not confirm your payment for order "
                f"<strong>{order.order_number}</strong>."
            ),
            summary_rows=[
                ("Order Number", order.order_number),
                ("Amount", f"৳{order.total}"),
                ("Reason", error_message or "Payment failed."),
            ],
            note="Please contact Buniadi support if you need help.",
        )

        send_notification(
            key="payment_failed",
            channel=NotificationChannel.EMAIL,
            recipient=order.customer_email,
            context=context,
            order=order,
            payment_intent=payment_intent,
            user=user,
            fallback_subject=f"Payment issue for Buniadi order {order.order_number}",
            fallback_message=html,
        )


def notify_low_stock(variant, stock=None, user=None):
    product = variant.product

    context = {
        "product_name": product.name,
        "variant_name": variant.name,
        "sku": variant.sku,
        "available_quantity": getattr(stock, "available_quantity", ""),
        "low_stock_threshold": getattr(stock, "low_stock_threshold", ""),
    }

    html = build_buniadi_email_html(
        title="Low stock alert",
        subtitle="Inventory attention required.",
        main_message=(
            f"Low stock detected for <strong>{product.name}</strong>."
        ),
        summary_rows=[
            ("Product", product.name),
            ("Variant", variant.name),
            ("SKU", variant.sku),
            ("Available Quantity", context["available_quantity"]),
            ("Low Stock Threshold", context["low_stock_threshold"]),
        ],
        note="Please update stock from inventory admin.",
    )

    send_notification(
        key="low_stock_admin",
        channel=NotificationChannel.ADMIN,
        recipient=get_admin_notification_recipient(),
        context=context,
        user=user,
        fallback_subject=f"Low stock alert: {product.name}",
        fallback_message=html,
    )