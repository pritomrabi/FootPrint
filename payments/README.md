# Payments App — Buniadi Django Ecommerce Backend

The `payments` app manages the payment lifecycle for Buniadi orders.

Orders app creates orders. Payments app does not create orders.

---

## Purpose

The payments app handles:

- COD payment support
- Future bKash/Nagad/SSLCommerz/Card structure
- PaymentIntent model
- PaymentTransaction model
- PaymentEvent history
- Payment status tracking
- Manual mark paid/unpaid/failed/cancelled from staff
- Idempotency-safe payment success handling
- Order `payment_status` updates
- Future gateway callback skeleton

---

## Important Architecture Rules

### Payments App Does Not Create Orders

Order creation belongs to:

```txt
orders