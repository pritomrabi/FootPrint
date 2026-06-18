# Pricing App — Buniadi Django Ecommerce Backend

The `pricing` app is the backend price calculation source of truth for Buniadi.

It handles campaign discounts, coupon discounts, free shipping coupons, delivery fee calculation, and final cart/checkout quote calculation.

---

## Purpose

The pricing app handles:

- ProductVariant price calculation
- Sale price support
- Campaign discount
- Coupon discount
- Free delivery coupon
- Minimum order amount check
- Cart quote calculation
- Checkout total calculation
- Coupon usage tracking
- Backend-only final price validation

---

## Important Architecture Rules

### Frontend Price Is Not Trusted

Frontend can show price for UI, but final cart/checkout/order price must be calculated by backend.

Correct rule:

```txt
Backend always calculates final price.