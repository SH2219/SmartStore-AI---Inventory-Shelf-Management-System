# SmartStore AI - Service Layer

## Overview

The service layer sits between routes and CRUD.

Current flow:

```text
API routes
-> services
-> CRUD
-> models
-> database
```

Services currently handle:

* business workflow
* cache reads and invalidation
* transaction commit/rollback orchestration
* soft-delete restore behavior
* auth token and session flow

## Current Service Modules

* `auth_service`
* `category_service`
* `product_type_service`
* `product_service`
* `store_service`
* `vendor_service`
* `compartment_service`
* `inventory_service`
* `purchase_service`
* `purchase_item_service`
* `bill_service`
* `bill_item_service`
* `product_suggestion_service`
* `category_suggestion_service`
* `transaction_service`

## Current Business Flow

```text
store created
-> categories loaded
-> product types loaded for selected category
-> products created
-> inventory added
-> purchases and bills recorded
```

## Auth Flow

Current auth services support:

* user registration
* login
* refresh-token rotation
* logout
* current-user retrieval through dependency injection

## Inventory Behavior

Inventory services currently support:

* full inventory list
* store-scoped inventory
* status-scoped inventory
* create-or-increment logic
* cache invalidation for related inventory views

## Cache Behavior

Redis-backed caching currently exists in services for:

* categories
* product types
* products
* stores
* vendors
* inventory

## ACID Behavior

Write services commit through a shared helper that:

* commits once at the end
* rolls back on failure
* refreshes ORM instances when needed

This keeps write flows consistent and avoids partial updates.

## Future Direction

Potential future service additions could include:

* AI recommendation orchestration
* analytics aggregation
* reporting workflows
* background-job coordination

Those are not implemented in the current code.
