# SmartStore AI - API Layer

## Overview

The API layer is the FastAPI entry point of the backend.

Current flow:

```text
Client -> API routes -> Services -> CRUD -> Models -> Database
```

The API layer is responsible for:

* defining HTTP routes
* parsing request data
* applying response models
* injecting dependencies
* translating missing resources into HTTP errors

## Current Folder Structure

API code lives in:

* `backend/app/api/dependencies.py`
* `backend/app/api/routes/__init__.py`
* `backend/app/api/routes/auth.py`
* `backend/app/api/routes/categories.py`
* `backend/app/api/routes/product_types.py`
* `backend/app/api/routes/products.py`
* `backend/app/api/routes/stores.py`
* `backend/app/api/routes/vendors.py`
* `backend/app/api/routes/compartments.py`
* `backend/app/api/routes/inventory.py`
* `backend/app/api/routes/purchases.py`
* `backend/app/api/routes/purchase_items.py`
* `backend/app/api/routes/bills.py`
* `backend/app/api/routes/bill_items.py`
* `backend/app/api/routes/product_suggestions.py`
* `backend/app/api/routes/category_suggestions.py`

## Main Application Connection

The FastAPI app is created in `backend/app/main.py`.

Current responsibilities in `main.py`:

* create the app
* repair legacy schema
* create tables
* include the combined API router
* seed default master data on startup
* expose `GET /`

## Router Aggregation

`backend/app/api/routes/__init__.py` imports each route module and registers it on `api_router`.

This currently includes:

* auth
* categories
* product types
* products
* stores
* vendors
* compartments
* inventory
* purchases
* purchase items
* bills
* bill items
* product suggestions
* category suggestions

## Dependency Management

`backend/app/api/dependencies.py` currently provides:

* database session lifecycle
* authenticated current-user lookup for auth-protected reads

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
* `GET /products/search`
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

## Current Route Pattern

Most route modules follow the same pattern:

1. declare an `APIRouter`
2. inject `get_db`
3. call a service function
4. return a response model
5. raise `404 Not Found` when a resource is missing

## Status Codes

Current route behavior mainly uses:

* `200 OK` for successful reads and updates
* `201 Created` for create operations
* `204 No Content` for logout
* `404 Not Found` for missing resources

## Request Validation

The API layer relies on schemas from `backend/app/schemas`.

Examples:

* `UserRegister`
* `UserLogin`
* `ProductCreate`
* `InventoryCreate`
* `PurchaseItemCreate`
* `BillItemCreate`

## Current Limits

The current API layer does not include:

* AI endpoints
* reporting endpoints
* analytics endpoints

Those would be future additions.
