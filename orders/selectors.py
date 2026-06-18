from .models import Order, OrderItem, OrderStatusHistory


def get_recent_orders(limit=20):
    return (
        Order.objects.select_related("user")
        .prefetch_related(
            "items",
            "items__product",
            "items__variant",
        )
        .order_by("-created_at")[:limit]
    )


def get_order_detail(order_number):
    return (
        Order.objects.select_related(
            "user",
            "address",
        )
        .prefetch_related(
            "items",
            "status_history",
        )
        .filter(order_number=order_number)
        .first()
    )


def get_orders_for_user(user):
    if user is None or not getattr(user, "is_authenticated", False):
        return Order.objects.none()

    return (
        Order.objects.filter(user=user)
        .prefetch_related(
            "items",
            "items__product",
            "items__variant",
        )
        .order_by("-created_at")
    )


def get_orders_by_status(status):
    return (
        Order.objects.filter(status=status)
        .select_related("user")
        .prefetch_related("items")
        .order_by("-created_at")
    )


def get_order_items(order):
    return (
        OrderItem.objects.filter(order=order)
        .select_related("product", "variant")
        .order_by("id")
    )


def get_order_status_history(order):
    return (
        OrderStatusHistory.objects.filter(order=order)
        .select_related("changed_by")
        .order_by("-created_at")
    )