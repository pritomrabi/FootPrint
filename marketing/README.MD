# Marketing App — Buniadi Django Ecommerce Backend

The `marketing` app handles display-focused promotional content for Buniadi.

It is responsible for banners, announcement bars, campaign display blocks, promo sections, and ad placement metadata.

It does not calculate prices, discounts, coupons, or final order totals.

---

## Purpose

The marketing app handles:

- Homepage slider / hero banners
- Announcement bar
- Shop/category/product promotional banners
- Promo sections
- Campaign blocks
- Ad placement configuration
- Product/category/collection-linked promotional display
- Marketing preview page

---

## Important Architecture Rules

### Marketing App Does Not Calculate Price

The marketing app may show promotional copy like:

```txt
Summer Campaign
Free Delivery Weekend
Use code BUNIADI10