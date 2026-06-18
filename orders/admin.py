from django.contrib import admin
from django.core.exceptions import ValidationError
from django.contrib import messages

from payments.models import PaymentIntent
from payments.services import (
    get_or_create_payment_intent,
    mark_cod_collected,
    mark_payment_failed,
)

from .models import Order, OrderAddress, OrderItem, OrderStatusHistory
from .services import cancel_order, change_order_status


class OrderAddressInline(admin.StackedInline):
    model = OrderAddress
    extra = 0
    can_delete = False
    readonly_fields = (
        "full_name",
        "phone",
        "email",
        "division",
        "city",
        "area",
        "address_line",
        "post_code",
        "delivery_note",
        "created_at",
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = (
        "product",
        "variant",
        "product_name",
        "variant_name",
        "sku",
        "image_url",
        "quantity",
        "unit_price",
        "line_subtotal",
        "campaign_code",
        "campaign_discount",
        "coupon_discount",
        "line_total",
        "created_at",
    )


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    can_delete = False
    readonly_fields = (
        "old_status",
        "new_status",
        "message",
        "changed_by",
        "created_at",
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "customer_name",
        "customer_phone",
        "status",
        "payment_method",
        "payment_status",
        "total",
        "created_at",
    )
    list_filter = (
        "status",
        "payment_method",
        "payment_status",
        "created_at",
    )
    search_fields = (
        "order_number",
        "customer_name",
        "customer_phone",
        "customer_email",
        "user__email",
        "user__username",
    )
    readonly_fields = (
        "order_number",
        "user",
        "customer_name",
        "customer_email",
        "customer_phone",
        "coupon_code",
        "subtotal",
        "campaign_discount",
        "coupon_discount",
        "delivery_fee",
        "shipping_discount",
        "total_discount",
        "total",
        "placed_at",
        "confirmed_at",
        "cancelled_at",
        "created_at",
        "updated_at",
    )
    inlines = [
        OrderAddressInline,
        OrderItemInline,
        OrderStatusHistoryInline,
    ]
    date_hierarchy = "created_at"
    actions = [
        "mark_confirmed",
        "mark_processing",
        "mark_packed",
        "mark_shipped",
        "mark_delivered",
        "mark_cancelled",
        "mark_payment_paid",
        "mark_payment_failed_action",
    ]

    fieldsets = (
        (
            "Order Info",
            {
                "fields": (
                    "order_number",
                    "user",
                    "status",
                    "payment_method",
                    "payment_status",
                )
            },
        ),
        (
            "Customer",
            {
                "fields": (
                    "customer_name",
                    "customer_email",
                    "customer_phone",
                )
            },
        ),
        (
            "Totals",
            {
                "fields": (
                    "coupon_code",
                    "subtotal",
                    "campaign_discount",
                    "coupon_discount",
                    "delivery_fee",
                    "shipping_discount",
                    "total_discount",
                    "total",
                )
            },
        ),
        (
            "Notes",
            {
                "fields": (
                    "customer_note",
                    "admin_note",
                )
            },
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "placed_at",
                    "confirmed_at",
                    "cancelled_at",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            super().save_model(request, obj, form, change)
            return

        old_order = Order.objects.filter(pk=obj.pk).first()

        if not old_order:
            super().save_model(request, obj, form, change)
            return

        previous_status = old_order.status
        requested_status = obj.status

        previous_payment_status = old_order.payment_status
        requested_payment_status = obj.payment_status

        status_changed = previous_status != requested_status
        payment_status_changed = previous_payment_status != requested_payment_status

        # Prevent direct admin save from bypassing service/payment logic.
        if status_changed:
            obj.status = previous_status

        if payment_status_changed:
            obj.payment_status = previous_payment_status

        super().save_model(request, obj, form, change)

        if status_changed:
            try:
                change_order_status(
                    order=obj,
                    new_status=requested_status,
                    user=request.user,
                    message=f"Status changed from admin: {previous_status} → {requested_status}",
                )
            except ValidationError as error:
                self.message_user(
                    request,
                    error.messages[0] if hasattr(error, "messages") else str(error),
                    level=messages.ERROR,
                )

        if payment_status_changed:
            try:
                if requested_payment_status == Order.PaymentStatus.PAID:
                    mark_cod_collected(
                        order=obj,
                        user=request.user,
                        note="Payment marked paid from Orders admin.",
                    )

                elif requested_payment_status == Order.PaymentStatus.FAILED:
                    intent = get_or_create_payment_intent(
                        order=obj,
                        gateway=PaymentIntent.Gateway.COD,
                        user=request.user,
                    )
                    mark_payment_failed(
                        intent=intent,
                        user=request.user,
                        raw_payload={"source": "orders_admin_payment_status_change"},
                        error_message="Payment marked failed from Orders admin.",
                    )

                else:
                    obj.payment_status = requested_payment_status
                    obj.save(update_fields=["payment_status", "updated_at"])

            except ValidationError as error:
                self.message_user(
                    request,
                    error.messages[0] if hasattr(error, "messages") else str(error),
                    level=messages.ERROR,
                )

    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "payment_method":
            kwargs["choices"] = [
                (Order.PaymentMethod.COD, "Cash on Delivery"),
            ]

        return super().formfield_for_choice_field(db_field, request, **kwargs)

    def mark_confirmed(self, request, queryset):
        for order in queryset:
            change_order_status(
                order,
                Order.Status.CONFIRMED,
                user=request.user,
                message="Marked confirmed from admin.",
            )

    def mark_processing(self, request, queryset):
        for order in queryset:
            change_order_status(
                order,
                Order.Status.PROCESSING,
                user=request.user,
                message="Marked processing from admin.",
            )

    def mark_packed(self, request, queryset):
        for order in queryset:
            change_order_status(
                order,
                Order.Status.PACKED,
                user=request.user,
                message="Marked packed from admin.",
            )

    def mark_shipped(self, request, queryset):
        for order in queryset:
            change_order_status(
                order,
                Order.Status.SHIPPED,
                user=request.user,
                message="Marked shipped from admin.",
            )

    def mark_delivered(self, request, queryset):
        for order in queryset:
            change_order_status(
                order,
                Order.Status.DELIVERED,
                user=request.user,
                message="Marked delivered from admin.",
            )

    def mark_cancelled(self, request, queryset):
        for order in queryset:
            try:
                cancel_order(
                    order,
                    user=request.user,
                    reason="Marked cancelled from admin.",
                )
            except ValidationError as error:
                self.message_user(
                    request,
                    f"{order.order_number}: {error.messages[0] if hasattr(error, 'messages') else str(error)}",
                    level=messages.ERROR,
                )

    def mark_payment_paid(self, request, queryset):
        for order in queryset:
            try:
                mark_cod_collected(
                    order=order,
                    user=request.user,
                    note="Payment marked paid from Orders admin bulk action.",
                )
            except ValidationError as error:
                self.message_user(
                    request,
                    f"{order.order_number}: {error.messages[0] if hasattr(error, 'messages') else str(error)}",
                    level=messages.ERROR,
                )

    def mark_payment_failed_action(self, request, queryset):
        for order in queryset:
            try:
                intent = get_or_create_payment_intent(
                    order=order,
                    gateway=PaymentIntent.Gateway.COD,
                    user=request.user,
                )
                mark_payment_failed(
                    intent=intent,
                    user=request.user,
                    raw_payload={"source": "orders_admin_bulk_payment_failed"},
                    error_message="Payment marked failed from Orders admin bulk action.",
                )
            except ValidationError as error:
                self.message_user(
                    request,
                    f"{order.order_number}: {error.messages[0] if hasattr(error, 'messages') else str(error)}",
                    level=messages.ERROR,
                )

    mark_confirmed.short_description = "Mark selected orders as confirmed"
    mark_processing.short_description = "Mark selected orders as processing"
    mark_packed.short_description = "Mark selected orders as packed"
    mark_shipped.short_description = "Mark selected orders as shipped"
    mark_delivered.short_description = "Mark selected orders as delivered"
    mark_cancelled.short_description = "Mark selected orders as cancelled"
    mark_payment_paid.short_description = "Mark selected orders payment as paid"
    mark_payment_failed_action.short_description = "Mark selected orders payment as failed"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "product_name",
        "variant_name",
        "sku",
        "quantity",
        "unit_price",
        "line_total",
        "created_at",
    )
    list_filter = (
        "created_at",
    )
    search_fields = (
        "order__order_number",
        "product_name",
        "variant_name",
        "sku",
    )
    readonly_fields = (
        "order",
        "product",
        "variant",
        "product_name",
        "variant_name",
        "sku",
        "image_url",
        "quantity",
        "unit_price",
        "line_subtotal",
        "campaign_code",
        "campaign_discount",
        "coupon_discount",
        "line_total",
        "created_at",
    )


@admin.register(OrderAddress)
class OrderAddressAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "full_name",
        "phone",
        "city",
        "area",
        "created_at",
    )
    search_fields = (
        "order__order_number",
        "full_name",
        "phone",
        "email",
        "city",
        "area",
        "address_line",
    )
    readonly_fields = (
        "order",
        "full_name",
        "phone",
        "email",
        "division",
        "city",
        "area",
        "address_line",
        "post_code",
        "delivery_note",
        "created_at",
    )


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "old_status",
        "new_status",
        "changed_by",
        "created_at",
    )
    list_filter = (
        "new_status",
        "created_at",
    )
    search_fields = (
        "order__order_number",
        "message",
        "changed_by__email",
        "changed_by__username",
    )
    readonly_fields = (
        "order",
        "old_status",
        "new_status",
        "message",
        "changed_by",
        "created_at",
    )