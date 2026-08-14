# SmartStore AI - API Design

## Overview

The current API is a REST-style FastAPI backend organized by feature router.

Base local URL:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Current Endpoint Groups

### Auth

* `POST /auth/register`
* `POST /auth/login`
* `POST /auth/refresh`
* `POST /auth/logout`
* `GET /auth/me`

### Categories

* `GET /categories/`
* `GET /categories/{category_id}`
* `POST /categories/`
* `PUT /categories/{category_id}`
* `DELETE /categories/{category_id}`
* `PATCH /categories/{category_id}/restore`

### Product Types

* `GET /product-types/`
* `GET /product-types/category/{category_id}`
* `GET /product-types/{product_type_id}`
* `POST /product-types/`
* `PUT /product-types/{product_type_id}`
* `DELETE /product-types/{product_type_id}`
* `PATCH /product-types/{product_type_id}/restore`

### Products

* `GET /products/`
* `GET /products/search?q={keyword}`
* `GET /products/search?q={keyword}&store_id={store_id}`
* `GET /products/{product_id}`
* `POST /products/`
* `PUT /products/{product_id}`
* `DELETE /products/{product_id}`
* `PATCH /products/{product_id}/restore`

### Stores

* `GET /stores/`
* `GET /stores/{store_id}`
* `POST /stores/`
* `PUT /stores/{store_id}`
* `DELETE /stores/{store_id}`
* `PATCH /stores/{store_id}/restore`

### Vendors

* `GET /vendors/`
* `GET /vendors/{vendor_id}`
* `POST /vendors/`
* `PUT /vendors/{vendor_id}`
* `DELETE /vendors/{vendor_id}`
* `PATCH /vendors/{vendor_id}/restore`

### Compartments

* `GET /compartments/`
* `GET /compartments/{compartment_id}`
* `POST /compartments/`
* `PUT /compartments/{compartment_id}`
* `DELETE /compartments/{compartment_id}`

### Inventory

* `GET /inventory/`
* `GET /inventory/store/{store_id}`
* `GET /inventory/store/{store_id}/status/{status}`
* `GET /inventory/{inventory_id}`
* `POST /inventory/`
* `PUT /inventory/{inventory_id}`
* `DELETE /inventory/{inventory_id}`

### Purchases

* `GET /purchases/`
* `GET /purchases/{purchase_id}`
* `POST /purchases/`

### Purchase Items

* `GET /purchase-items/purchase/{purchase_id}`
* `GET /purchase-items/{purchase_item_id}`
* `POST /purchase-items/`

### Bills

* `GET /bills/`
* `GET /bills/store/{store_id}`
* `GET /bills/{bill_id}`
* `POST /bills/`

### Bill Items

* `GET /bill-items/bill/{bill_id}`
* `GET /bill-items/{bill_item_id}`
* `POST /bill-items/`

### Suggestions

* `GET /product-suggestions/`
* `GET /product-suggestions/{suggestion_id}`
* `POST /product-suggestions/`
* `GET /category-suggestions/`
* `GET /category-suggestions/{suggestion_id}`
* `POST /category-suggestions/`

### Root

* `GET /`

## Current Design Notes

* routes are grouped by feature
* request and response validation uses Pydantic schemas
* services handle business logic
* CRUD modules handle database access
* soft delete is exposed explicitly through restore endpoints

## Not Currently Implemented

The current backend does not implement:

* `/ai/recommendations`
* `/billing`
* `/inventory/update`

Use the current routes above instead.
