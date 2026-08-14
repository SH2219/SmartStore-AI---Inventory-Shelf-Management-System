# SmartStore AI - Database Design

## Overview

The database is designed around retail operations and user authentication.

The most important domain split is:

* `Category` = store/business category
* `ProductType` = generic item type
* `Product` = actual sellable product

## Current Tables

### Auth Tables

* `users`
* `user_sessions`

### Master Data

* `categories`
* `product_types`
* `stores`
* `vendors`

### Mapping Data

* `category_product_types`

### Operational Data

* `products`
* `compartments`
* `inventory`
* `purchases`
* `purchase_items`
* `bills`
* `bill_items`

### Suggestion Data

* `product_suggestions`
* `category_suggestions`

## Entity Meaning

### User

Authenticated user account.

Key fields:

* `id`
* `email`
* `full_name`
* `password_hash`
* `role`
* `is_active`
* `created_at`

### UserSession

Stored refresh-token session.

Key fields:

* `id`
* `user_id`
* `refresh_token_hash`
* `expires_at`
* `is_revoked`
* `created_at`

### Category

Broad store category such as `Supermart`, `Medical`, or `Clothing`.

### ProductType

Generic item type such as `Milk`, `Juice`, or `Tablet`.

### CategoryProductType

Mapping table that links categories to allowed product types.

### Product

Actual sellable item.

Key fields:

* `id`
* `name`
* `barcode`
* `unit`
* `product_type_id`

### Store

Physical store.

### Vendor

Supplier used for incoming purchases.

### Compartment

Shelf or storage location inside a store.

### Inventory

Core stock table that links store, product, and optional compartment.

Key fields:

* `store_id`
* `product_id`
* `compartment_id`
* `quantity`
* `status`
* `updated_at`

### Purchase / PurchaseItem

Incoming stock records.

`PurchaseItem` stores:

* `purchase_id`
* `product_id`
* `quantity`
* `cost_price`

### Bill / BillItem

Sales records.

`BillItem` stores:

* `bill_id`
* `product_id`
* `quantity`
* `price`

### ProductSuggestion / CategorySuggestion

Tables for capturing missing data suggestions from users.

## Relationship Flow

```text
Category <-> CategoryProductType <-> ProductType -> Product
```

```text
Store -> Compartment
Store -> Inventory
Store -> Purchase -> PurchaseItem
Store -> Bill -> BillItem
Vendor -> Purchase
Product -> Inventory / PurchaseItem / BillItem
User -> UserSession
```

## Current Constraints

Important uniqueness constraints:

* `inventory(store_id, product_id, compartment_id, status)`
* `category_product_types(category_id, product_type_id)`

Soft delete is used on:

* categories
* product types
* products
* stores
* vendors
