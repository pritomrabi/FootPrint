# Apps Overview

## accounts
Handles user, admin, profile, saved address, OTP registration, login, password reset.

## core
Global store settings, feature flags, audit logs, health check.

## catalog
Category, product, product variant, product images, attributes, collections, related products.

## inventory
Variant stock, reserved stock, stock movement, low stock alert, manual stock adjustment.

## pricing
Regular price, sale price, coupon, discount, delivery fee, final quote calculation.

## cart
Session cart first. Add, update, remove cart items. Uses pricing quote.

## wishlist
Saved products for users. Guest wishlist can use session/localStorage first.

## orders
Checkout, order, order items, address snapshot, status history, order note.

## payments
COD first. PaymentIntent and Transaction model for bKash/Nagad/SSLCommerz later.

## shipping
Delivery zone, delivery fee, shipment, courier provider, tracking timeline.

## reviews
Product rating, review, review image, verified purchase, moderation.

## notifications
Order placed/confirmed/shipped/delivered notification logs and utilities.

## analytics
Product view, add to cart, wishlist add, checkout started, order placed, review submitted.