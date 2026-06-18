from django.core.exceptions import ValidationError
from django.db import transaction

from .models import InventoryStock, StockMovement


class InsufficientStockError(ValidationError):
    pass


class InsufficientReservedStockError(ValidationError):
    pass


def validate_positive_quantity(quantity):
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise ValidationError("Quantity must be a valid number.")

    if quantity <= 0:
        raise ValidationError("Quantity must be greater than zero.")

    return quantity


def get_or_create_stock(variant):
    stock, _ = InventoryStock.objects.get_or_create(
        variant=variant,
        defaults={
            "available_quantity": 0,
            "reserved_quantity": 0,
            "low_stock_threshold": 5,
            "is_tracking_enabled": True,
            "allow_backorder": False,
        },
    )
    return stock


def has_stock(variant, quantity):
    quantity = validate_positive_quantity(quantity)
    stock = get_or_create_stock(variant)
    return stock.can_reserve(quantity)


def create_stock_movement(
    stock,
    movement_type,
    quantity,
    before_available,
    after_available,
    before_reserved,
    after_reserved,
    reference_type="",
    reference_id="",
    user=None,
    reason="",
):
    if user is not None and not getattr(user, "is_authenticated", False):
        user = None

    return StockMovement.objects.create(
        stock=stock,
        variant=stock.variant,
        movement_type=movement_type,
        quantity=quantity,
        before_available=before_available,
        after_available=after_available,
        before_reserved=before_reserved,
        after_reserved=after_reserved,
        reason=reason or "",
        reference_type=reference_type or "",
        reference_id=str(reference_id) if reference_id else "",
        created_by=user,
    )


@transaction.atomic
def reserve_stock(
    variant,
    quantity,
    reference_type="",
    reference_id="",
    user=None,
    reason="",
):
    quantity = validate_positive_quantity(quantity)

    get_or_create_stock(variant)

    stock = InventoryStock.objects.select_for_update().get(variant=variant)

    before_available = stock.available_quantity
    before_reserved = stock.reserved_quantity

    if not stock.can_reserve(quantity):
        raise InsufficientStockError(
            f"Insufficient stock for SKU {variant.sku}. "
            f"Available: {stock.available_quantity}, Requested: {quantity}."
        )

    if stock.is_tracking_enabled:
        stock.available_quantity -= quantity
        stock.reserved_quantity += quantity
        stock.save(update_fields=["available_quantity", "reserved_quantity", "updated_at"])

    create_stock_movement(
        stock=stock,
        movement_type=StockMovement.MovementType.ORDER_RESERVED,
        quantity=quantity,
        before_available=before_available,
        after_available=stock.available_quantity,
        before_reserved=before_reserved,
        after_reserved=stock.reserved_quantity,
        reference_type=reference_type,
        reference_id=reference_id,
        user=user,
        reason=reason or "Stock reserved for order.",
    )

    return stock


@transaction.atomic
def release_stock(
    variant,
    quantity,
    reference_type="",
    reference_id="",
    user=None,
    reason="",
):
    quantity = validate_positive_quantity(quantity)

    get_or_create_stock(variant)

    stock = InventoryStock.objects.select_for_update().get(variant=variant)

    before_available = stock.available_quantity
    before_reserved = stock.reserved_quantity

    if stock.is_tracking_enabled and stock.reserved_quantity < quantity:
        raise InsufficientReservedStockError(
            f"Insufficient reserved stock for SKU {variant.sku}. "
            f"Reserved: {stock.reserved_quantity}, Requested release: {quantity}."
        )

    if stock.is_tracking_enabled:
        stock.reserved_quantity -= quantity
        stock.available_quantity += quantity
        stock.save(update_fields=["available_quantity", "reserved_quantity", "updated_at"])

    create_stock_movement(
        stock=stock,
        movement_type=StockMovement.MovementType.ORDER_RELEASED,
        quantity=quantity,
        before_available=before_available,
        after_available=stock.available_quantity,
        before_reserved=before_reserved,
        after_reserved=stock.reserved_quantity,
        reference_type=reference_type,
        reference_id=reference_id,
        user=user,
        reason=reason or "Reserved stock released.",
    )

    return stock


@transaction.atomic
def confirm_stock_deduction(
    variant,
    quantity,
    reference_type="",
    reference_id="",
    user=None,
    reason="",
):
    """
    Final stock deduction after payment success/COD confirmation.

    Important:
    - available_quantity was already reduced during reserve_stock().
    - So here only reserved_quantity decreases.
    - available_quantity does not increase.
    """
    quantity = validate_positive_quantity(quantity)

    get_or_create_stock(variant)

    stock = InventoryStock.objects.select_for_update().get(variant=variant)

    before_available = stock.available_quantity
    before_reserved = stock.reserved_quantity

    if stock.is_tracking_enabled and stock.reserved_quantity < quantity:
        raise InsufficientReservedStockError(
            f"Insufficient reserved stock for SKU {variant.sku}. "
            f"Reserved: {stock.reserved_quantity}, Requested confirm: {quantity}."
        )

    if stock.is_tracking_enabled:
        stock.reserved_quantity -= quantity
        stock.save(update_fields=["reserved_quantity", "updated_at"])

    create_stock_movement(
        stock=stock,
        movement_type=StockMovement.MovementType.ORDER_CONFIRMED,
        quantity=quantity,
        before_available=before_available,
        after_available=stock.available_quantity,
        before_reserved=before_reserved,
        after_reserved=stock.reserved_quantity,
        reference_type=reference_type,
        reference_id=reference_id,
        user=user,
        reason=reason or "Reserved stock confirmed and deducted.",
    )

    return stock


@transaction.atomic
def adjust_stock(
    variant,
    new_available_quantity,
    user=None,
    reason="",
):
    try:
        new_available_quantity = int(new_available_quantity)
    except (TypeError, ValueError):
        raise ValidationError("New available quantity must be a valid number.")

    if new_available_quantity < 0:
        raise ValidationError("New available quantity cannot be negative.")

    get_or_create_stock(variant)

    stock = InventoryStock.objects.select_for_update().get(variant=variant)

    before_available = stock.available_quantity
    before_reserved = stock.reserved_quantity

    stock.available_quantity = new_available_quantity
    stock.save(update_fields=["available_quantity", "updated_at"])

    quantity_difference = abs(stock.available_quantity - before_available)

    create_stock_movement(
        stock=stock,
        movement_type=StockMovement.MovementType.MANUAL_ADJUST,
        quantity=quantity_difference,
        before_available=before_available,
        after_available=stock.available_quantity,
        before_reserved=before_reserved,
        after_reserved=stock.reserved_quantity,
        user=user,
        reason=reason or "Manual stock adjustment.",
    )

    return stock


@transaction.atomic
def add_stock(
    variant,
    quantity,
    user=None,
    reason="",
):
    quantity = validate_positive_quantity(quantity)

    get_or_create_stock(variant)

    stock = InventoryStock.objects.select_for_update().get(variant=variant)

    before_available = stock.available_quantity
    before_reserved = stock.reserved_quantity

    stock.available_quantity += quantity
    stock.save(update_fields=["available_quantity", "updated_at"])

    create_stock_movement(
        stock=stock,
        movement_type=StockMovement.MovementType.STOCK_IN,
        quantity=quantity,
        before_available=before_available,
        after_available=stock.available_quantity,
        before_reserved=before_reserved,
        after_reserved=stock.reserved_quantity,
        user=user,
        reason=reason or "Stock added.",
    )

    return stock


@transaction.atomic
def remove_stock(
    variant,
    quantity,
    user=None,
    reason="",
):
    quantity = validate_positive_quantity(quantity)

    get_or_create_stock(variant)

    stock = InventoryStock.objects.select_for_update().get(variant=variant)

    before_available = stock.available_quantity
    before_reserved = stock.reserved_quantity

    if stock.available_quantity < quantity:
        raise InsufficientStockError(
            f"Insufficient available stock for SKU {variant.sku}. "
            f"Available: {stock.available_quantity}, Requested removal: {quantity}."
        )

    stock.available_quantity -= quantity
    stock.save(update_fields=["available_quantity", "updated_at"])

    create_stock_movement(
        stock=stock,
        movement_type=StockMovement.MovementType.STOCK_OUT,
        quantity=quantity,
        before_available=before_available,
        after_available=stock.available_quantity,
        before_reserved=before_reserved,
        after_reserved=stock.reserved_quantity,
        user=user,
        reason=reason or "Stock removed.",
    )

    return stock