# Wishlist App — Buniadi Django Ecommerce Backend

The `wishlist` app handles saved products for Buniadi.

It supports guest wishlist using session and logged-in user wishlist using database.

Wishlist does not create orders, update cart, reserve stock, or calculate price.

---

## Purpose

The wishlist app handles:

- Save product
- Remove product
- Toggle product
- Guest session wishlist
- Logged-in database wishlist
- Wishlist page
- Wishlist count context processor
- Product card heart active/inactive support
- Future guest wishlist sync after login

---

## Architecture Rules

### Wishlist Does Not Create Order

Order creation belongs to:

```txt
orders