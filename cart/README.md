# Cart App — Buniadi Django Ecommerce Backend

The `cart` app handles session-based cart functionality for Buniadi.

This app is session-first for MVP and keeps simple database models for future logged-in cart support.

---

## Purpose

The cart app handles:

- Guest user cart
- Session-based cart
- Add to cart
- Update quantity
- Remove item
- Clear cart
- Coupon code storage in session
- Cart page
- Cart quote display using pricing app
- Future mini cart/context helper

---

## Important Architecture Rules

### Cart Does Not Calculate Final Price

Cart app does not calculate final trusted price by itself.

Cart calls:

```python
pricing.services.calculate_cart_quote()