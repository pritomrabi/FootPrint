from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import PaymentEvent, PaymentIntent, PaymentTransaction


class PaymentTransactionInline(admin.TabularInline):
    model = PaymentTransaction
    extra = 0
    can_delete = False
    readonly_fields = (
        "transaction_number",
        "transaction_type",
        "status",
        "amount",
        "currency",
        "gateway_reference",
        "provider_transaction_id",
        "raw_payload",
        "note",
        "created_by",
        "created_at",
    )


class PaymentEventInline(admin.TabularInline):
    model = PaymentEvent
    extra = 0
    can_delete = False
    readonly_fields = (
        "event_type",
        "message",
        "metadata",
        "created_by",
        "created_at",
    )


@admin.register(PaymentIntent)
class PaymentIntentAdmin(admin.ModelAdmin):
    list_display = (
        "intent_number",
        "order_link",
        "gateway",
        "status",
        "amount",
        "currency",
        "gateway_reference",
        "paid_at",
        "created_at",
    )
    list_filter = (
        "gateway",
        "status",
        "currency",
        "created_at",
        "paid_at",
        "cancelled_at",
    )
    search_fields = (
        "intent_number",
        "order__order_number",
        "order__customer_name",
        "order__customer_phone",
        "gateway_reference",
        "idempotency_key",
    )
    readonly_fields = (
        "order",
        "intent_number",
        "amount",
        "currency",
        "idempotency_key",
        "checkout_url",
        "raw_request",
        "raw_response",
        "error_message",
        "created_by",
        "created_at",
        "updated_at",
        "paid_at",
        "cancelled_at",
    )
    inlines = [
        PaymentTransactionInline,
        PaymentEventInline,
    ]
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Intent",
            {
                "fields": (
                    "order",
                    "intent_number",
                    "gateway",
                    "status",
                    "amount",
                    "currency",
                    "idempotency_key",
                )
            },
        ),
        (
            "Gateway",
            {
                "fields": (
                    "gateway_reference",
                    "checkout_url",
                    "raw_request",
                    "raw_response",
                    "error_message",
                )
            },
        ),
        (
            "Audit",
            {
                "fields": (
                    "created_by",
                    "created_at",
                    "updated_at",
                    "paid_at",
                    "cancelled_at",
                )
            },
        ),
    )

    def order_link(self, obj):
        url = reverse("admin:orders_order_change", args=[obj.order_id])
        return format_html('<a href="{}">{}</a>', url, obj.order.order_number)

    order_link.short_description = "Order"


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = (
        "transaction_number",
        "intent_link",
        "order_link",
        "transaction_type",
        "status",
        "amount",
        "currency",
        "gateway_reference",
        "provider_transaction_id",
        "created_at",
    )
    list_filter = (
        "transaction_type",
        "status",
        "currency",
        "created_at",
    )
    search_fields = (
        "transaction_number",
        "intent__intent_number",
        "order__order_number",
        "gateway_reference",
        "provider_transaction_id",
        "note",
    )
    readonly_fields = (
        "intent",
        "order",
        "transaction_number",
        "transaction_type",
        "status",
        "amount",
        "currency",
        "gateway_reference",
        "provider_transaction_id",
        "raw_payload",
        "note",
        "created_by",
        "created_at",
    )
    date_hierarchy = "created_at"

    def intent_link(self, obj):
        url = reverse("admin:payments_paymentintent_change", args=[obj.intent_id])
        return format_html('<a href="{}">{}</a>', url, obj.intent.intent_number)

    intent_link.short_description = "Intent"

    def order_link(self, obj):
        url = reverse("admin:orders_order_change", args=[obj.order_id])
        return format_html('<a href="{}">{}</a>', url, obj.order.order_number)

    order_link.short_description = "Order"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(PaymentEvent)
class PaymentEventAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "intent_link",
        "order_link",
        "event_type",
        "created_by",
    )
    list_filter = (
        "event_type",
        "created_at",
    )
    search_fields = (
        "intent__intent_number",
        "order__order_number",
        "event_type",
        "message",
    )
    readonly_fields = (
        "intent",
        "order",
        "event_type",
        "message",
        "metadata",
        "created_by",
        "created_at",
    )
    date_hierarchy = "created_at"

    def intent_link(self, obj):
        url = reverse("admin:payments_paymentintent_change", args=[obj.intent_id])
        return format_html('<a href="{}">{}</a>', url, obj.intent.intent_number)

    intent_link.short_description = "Intent"

    def order_link(self, obj):
        url = reverse("admin:orders_order_change", args=[obj.order_id])
        return format_html('<a href="{}">{}</a>', url, obj.order.order_number)

    order_link.short_description = "Order"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser