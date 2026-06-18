# Orders App — Buniadi Django Ecommerce Backend

The `orders` app handles checkout and real order creation for Buniadi.

Cart is temporary. Orders are the permanent purchase records.

---

## Purpose

The orders app handles:

- Checkout form
- Guest checkout
- Logged-in customer checkout
- Session cart to order creation
- Address snapshot
- Product/variant/price snapshot
- Order item snapshot
- Order status history
- COD payment method first
- Inventory reserve/confirm flow
- Pricing quote usage
- Order success page
- Order detail page
- Staff order management

---

## Important Architecture Rules

### Orders App Does Not Calculate Price Manually

Orders app uses:

```python
pricing.services.calculate_cart_quote()