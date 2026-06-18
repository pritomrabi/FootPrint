from django.core.exceptions import ValidationError
from django.db import transaction
from inventory.models import InventoryStock
from catalog.models import ProductVariant
from pricing.services import calculate_cart_quote

from .models import Cart, CartItem


CART_SESSION_KEY = "buniadi_cart"
MAX_CART_ITEM_QUANTITY = 99


def get_variant_stock(variant):
    try:
        return variant.inventory_stock
    except InventoryStock.DoesNotExist:
        return None
    except Exception:
        return None


def validate_variant_stock(variant, requested_quantity):
    stock = get_variant_stock(variant)

    if stock is None:
        raise ValidationError(f"{variant.product.name} is out of stock.")

    if not stock.can_reserve(requested_quantity):
        raise ValidationError(
            f"Insufficient stock for SKU {variant.sku}. "
            f"Available: {stock.available_to_sell}, Requested: {requested_quantity}."
        )

    return stock.available_to_sell

def is_logged_in(request):
    return bool(getattr(request, "user", None) and request.user.is_authenticated)


def clean_quantity(quantity, default=1):
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = default

    return quantity


def get_cart_session(request):
    """
    Guest cart storage.

    Logged-in user cart is stored in database, but this function is kept
    for guest cart and for session-to-database merge after login.
    """
    cart = request.session.get(CART_SESSION_KEY)

    if not isinstance(cart, dict):
        cart = {}

    if "items" not in cart or not isinstance(cart.get("items"), dict):
        cart["items"] = {}

    if "coupon_code" not in cart:
        cart["coupon_code"] = ""

    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True

    return cart


def save_cart_session(request, cart):
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True
    return cart


def get_or_create_user_cart(user):
    cart = (
        Cart.objects.filter(
            user=user,
            is_active=True,
        )
        .order_by("-updated_at")
        .first()
    )

    if cart:
        return cart

    return Cart.objects.create(
        user=user,
        is_active=True,
    )


def get_active_variant(variant_id):
    return (
        ProductVariant.objects.select_related(
            "product",
            "product__category",
        )
        .filter(
            pk=variant_id,
            is_active=True,
            product__is_active=True,
            product__category__is_active=True,
        )
        .first()
    )


def normalize_quantity(quantity):
    quantity = clean_quantity(quantity)

    if quantity <= 0:
        raise ValidationError("Quantity must be greater than zero.")

    if quantity > MAX_CART_ITEM_QUANTITY:
        quantity = MAX_CART_ITEM_QUANTITY

    return quantity


@transaction.atomic
def add_to_user_cart(user, variant, quantity):
    cart = get_or_create_user_cart(user)

    item, created = CartItem.objects.select_for_update().get_or_create(
        cart=cart,
        variant=variant,
        defaults={
            "quantity": 0,
        },
    )

    requested_quantity = item.quantity + quantity

    if requested_quantity > MAX_CART_ITEM_QUANTITY:
        requested_quantity = MAX_CART_ITEM_QUANTITY

    validate_variant_stock(variant, requested_quantity)

    item.quantity = requested_quantity
    item.save(update_fields=["quantity", "updated_at"])

    cart.save(update_fields=["updated_at"])

    return cart

def add_to_session_cart(request, variant, quantity):
    cart = get_cart_session(request)
    items = cart["items"]

    key = str(variant.id)

    existing_quantity = clean_quantity(
        items.get(key, {}).get("quantity", 0),
        default=0,
    )

    new_quantity = existing_quantity + quantity

    if new_quantity > MAX_CART_ITEM_QUANTITY:
        new_quantity = MAX_CART_ITEM_QUANTITY

    validate_variant_stock(variant, new_quantity)

    items[key] = {
        "variant_id": variant.id,
        "quantity": new_quantity,
    }

    save_cart_session(request, cart)

    return cart

def add_to_cart(request, variant_id, quantity=1):
    quantity = normalize_quantity(quantity)

    variant = get_active_variant(variant_id)

    if variant is None:
        raise ValidationError("Product variant not found or inactive.")

    if is_logged_in(request):
        return add_to_user_cart(request.user, variant, quantity)

    return add_to_session_cart(request, variant, quantity)


@transaction.atomic
def update_user_cart_item(user, variant, quantity):
    cart = get_or_create_user_cart(user)

    if quantity <= 0:
        CartItem.objects.filter(cart=cart, variant=variant).delete()
        cart.save(update_fields=["updated_at"])
        return cart

    quantity = min(quantity, MAX_CART_ITEM_QUANTITY)

    validate_variant_stock(variant, quantity)

    item, _ = CartItem.objects.select_for_update().get_or_create(
        cart=cart,
        variant=variant,
        defaults={
            "quantity": quantity,
        },
    )

    item.quantity = quantity
    item.save(update_fields=["quantity", "updated_at"])

    cart.save(update_fields=["updated_at"])

    return cart

def update_session_cart_item(request, variant, quantity):
    cart = get_cart_session(request)
    items = cart["items"]
    key = str(variant.id)

    if quantity <= 0:
        items.pop(key, None)
        save_cart_session(request, cart)
        return cart

    quantity = min(quantity, MAX_CART_ITEM_QUANTITY)

    validate_variant_stock(variant, quantity)

    items[key] = {
        "variant_id": variant.id,
        "quantity": quantity,
    }

    save_cart_session(request, cart)

    return cart


def update_cart_item(request, variant_id, quantity):
    quantity = clean_quantity(quantity, default=1)

    variant = get_active_variant(variant_id)

    if variant is None:
        if is_logged_in(request):
            cart = get_or_create_user_cart(request.user)
            CartItem.objects.filter(cart=cart, variant_id=variant_id).delete()
            return cart

        cart = get_cart_session(request)
        cart["items"].pop(str(variant_id), None)
        save_cart_session(request, cart)
        raise ValidationError("Product variant not found or inactive.")

    if is_logged_in(request):
        return update_user_cart_item(request.user, variant, quantity)

    return update_session_cart_item(request, variant, quantity)


@transaction.atomic
def remove_from_user_cart(user, variant_id):
    cart = get_or_create_user_cart(user)
    CartItem.objects.filter(cart=cart, variant_id=variant_id).delete()
    cart.save(update_fields=["updated_at"])
    return cart


def remove_from_session_cart(request, variant_id):
    cart = get_cart_session(request)
    cart["items"].pop(str(variant_id), None)
    save_cart_session(request, cart)
    return cart


def remove_from_cart(request, variant_id):
    if is_logged_in(request):
        return remove_from_user_cart(request.user, variant_id)

    return remove_from_session_cart(request, variant_id)


@transaction.atomic
def clear_user_cart(user):
    cart = get_or_create_user_cart(user)
    cart.items.all().delete()
    cart.coupon_code = ""
    cart.save(update_fields=["coupon_code", "updated_at"])
    return cart


def clear_session_cart(request):
    cart = {
        "items": {},
        "coupon_code": "",
    }

    save_cart_session(request, cart)

    return cart


def clear_cart(request):
    if is_logged_in(request):
        return clear_user_cart(request.user)

    return clear_session_cart(request)


@transaction.atomic
def set_user_cart_coupon(user, coupon_code):
    cart = get_or_create_user_cart(user)
    cart.coupon_code = coupon_code.strip().upper() if coupon_code else ""
    cart.save(update_fields=["coupon_code", "updated_at"])
    return cart


def set_session_cart_coupon(request, coupon_code):
    cart = get_cart_session(request)
    cart["coupon_code"] = coupon_code.strip().upper() if coupon_code else ""
    save_cart_session(request, cart)
    return cart


def set_cart_coupon(request, coupon_code):
    if is_logged_in(request):
        return set_user_cart_coupon(request.user, coupon_code)

    return set_session_cart_coupon(request, coupon_code)


@transaction.atomic
def clear_user_cart_coupon(user):
    cart = get_or_create_user_cart(user)
    cart.coupon_code = ""
    cart.save(update_fields=["coupon_code", "updated_at"])
    return cart


def clear_session_cart_coupon(request):
    cart = get_cart_session(request)
    cart["coupon_code"] = ""
    save_cart_session(request, cart)
    return cart


def clear_cart_coupon(request):
    if is_logged_in(request):
        return clear_user_cart_coupon(request.user)

    return clear_session_cart_coupon(request)


def get_cart_coupon_code(request):
    if is_logged_in(request):
        cart = get_or_create_user_cart(request.user)
        return cart.coupon_code or ""

    cart = get_cart_session(request)
    return cart.get("coupon_code", "") or ""


def get_user_cart_items(request):
    cart = get_or_create_user_cart(request.user)

    items = (
        CartItem.objects.select_related(
            "variant",
            "variant__product",
            "variant__product__category",
        )
        .prefetch_related(
            "variant__product__media",
        )
        .filter(cart=cart)
        .order_by("-updated_at")
    )

    cart_items = []
    invalid_item_ids = []

    for item in items:
        variant = item.variant

        if (
            not variant.is_active
            or not variant.product.is_active
            or not variant.product.category.is_active
            or item.quantity <= 0
        ):
            invalid_item_ids.append(item.id)
            continue

        quantity = min(item.quantity, MAX_CART_ITEM_QUANTITY)

        if quantity != item.quantity:
            item.quantity = quantity
            item.save(update_fields=["quantity", "updated_at"])

        cart_items.append(
            {
                "variant": variant,
                "variant_id": variant.id,
                "quantity": quantity,
                "cart_item": item,
            }
        )

    if invalid_item_ids:
        CartItem.objects.filter(id__in=invalid_item_ids).delete()

    return cart_items


def get_session_cart_items(request):
    cart = get_cart_session(request)
    items = cart.get("items", {})

    cleaned_items = {}
    cart_items = []
    variant_ids = []

    for key, item in items.items():
        variant_id = item.get("variant_id")
        quantity = clean_quantity(item.get("quantity", 1))

        if not variant_id or quantity <= 0:
            continue

        variant_ids.append(variant_id)

    variants = (
        ProductVariant.objects.select_related(
            "product",
            "product__category",
        )
        .prefetch_related(
            "product__media",
        )
        .filter(
            id__in=variant_ids,
            is_active=True,
            product__is_active=True,
            product__category__is_active=True,
        )
    )

    variant_map = {variant.id: variant for variant in variants}

    for key, item in items.items():
        variant_id = item.get("variant_id")
        quantity = clean_quantity(item.get("quantity", 1))

        variant = variant_map.get(variant_id)

        if variant is None or quantity <= 0:
            continue

        quantity = min(quantity, MAX_CART_ITEM_QUANTITY)

        cleaned_items[str(variant.id)] = {
            "variant_id": variant.id,
            "quantity": quantity,
        }

        cart_items.append(
            {
                "variant": variant,
                "variant_id": variant.id,
                "quantity": quantity,
            }
        )

    if cleaned_items != items:
        cart["items"] = cleaned_items
        save_cart_session(request, cart)

    return cart_items


def get_cart_items(request):
    if is_logged_in(request):
        return get_user_cart_items(request)

    return get_session_cart_items(request)


def get_cart_quote(request):
    cart_items = get_cart_items(request)

    quote_items = [
        {
            "variant_id": item["variant_id"],
            "quantity": item["quantity"],
        }
        for item in cart_items
    ]

    user = request.user if is_logged_in(request) else None

    return calculate_cart_quote(
        cart_items=quote_items,
        coupon_code=get_cart_coupon_code(request),
        user=user,
    )


def get_cart_count(request):
    cart_items = get_cart_items(request)
    return sum(item["quantity"] for item in cart_items)


@transaction.atomic
def merge_session_cart_to_user_cart(request):
    """
    Call this after successful login.

    Guest session cart will be merged into the logged-in user's database cart.
    """
    if not is_logged_in(request):
        return None

    session_cart = get_cart_session(request)
    session_items = session_cart.get("items", {})
    session_coupon_code = session_cart.get("coupon_code", "")

    user_cart = get_or_create_user_cart(request.user)

    for key, item in session_items.items():
        variant_id = item.get("variant_id")
        quantity = clean_quantity(item.get("quantity", 1))

        if not variant_id or quantity <= 0:
            continue

        variant = get_active_variant(variant_id)

        if variant is None:
            continue

        add_to_user_cart(
            user=request.user,
            variant=variant,
            quantity=quantity,
        )

    if session_coupon_code and not user_cart.coupon_code:
        user_cart.coupon_code = session_coupon_code.strip().upper()
        user_cart.save(update_fields=["coupon_code", "updated_at"])

    clear_session_cart(request)

    return user_cart