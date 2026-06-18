# Inventory App — Buniadi Django Ecommerce Backend

The `inventory` app manages ProductVariant-wise stock for Buniadi.

Inventory is connected to `catalog.ProductVariant`.

Catalog does not store stock.

---

## Purpose

The inventory app handles:

- ProductVariant/SKU-wise stock
- Available stock
- Reserved stock
- Low stock detection
- Out of stock detection
- Oversell prevention
- Manual stock adjustment
- Stock movement history
- Future order reserve/release/confirm stock flow

---

## Important Architecture Rules

### Stock Is Not In Catalog

Catalog only stores product and variant information.

Inventory stores stock.

```txt
catalog.ProductVariant -> inventory.InventoryStock