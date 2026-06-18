# Shipping App — Buniadi Django Ecommerce Backend

The `shipping` app manages delivery zones, courier providers, shipment creation, tracking codes, and shipment status timeline for Buniadi.

Shipping app does not create orders, update payment status, or update inventory stock.

---

## Purpose

The shipping app handles:

- Delivery zone management
- Courier provider management
- Order-wise shipment creation
- Tracking code and tracking URL
- Shipment status timeline
- Manual tracking update from staff
- Order status shipped/delivered update support
- Future courier API structure for Pathao/Steadfast/RedX

---

## Important Architecture Rules

### Shipping App Does Not Create Orders

Order creation belongs to:

```txt
orders