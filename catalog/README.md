# Catalog App — Buniadi Django Ecommerce Backend

The `catalog` app handles the product catalog system for Buniadi.

This app is responsible for product discovery and product information only.

It does not manage cart, stock, orders, payments, reviews, or shipping.

---

## Purpose

The catalog app handles:

- Category system
- Product/SPU system
- ProductVariant/SKU system
- Product images and media
- Product attributes
- Product collections
- Product list page
- Product detail page
- Category detail page
- Reusable selectors for future apps

---

## Important Business Rules

### Product = Main Item / SPU

`Product` represents the main product.

Example:

```txt
Natural Jute Area Rug