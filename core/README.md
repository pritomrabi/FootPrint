# Core App — Buniadi Django Ecommerce Backend

The `core` app is the global utility and configuration layer for the Buniadi ecommerce backend.

This app should stay clean and lightweight. It should not contain product, cart, order, payment, shipping, review, or inventory business logic.

---

## Purpose

The core app handles:

- Global site/store settings
- Feature flags
- Audit logs
- Health check page
- Settings overview page
- Reusable helper utilities
- Shared project-level helpers

---

## Current URLs

The project-level `urls.py` should include:

```python
path("core/", include("core.urls"))