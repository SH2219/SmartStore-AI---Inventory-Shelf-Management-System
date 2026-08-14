# SmartStore AI - CRUD Layer

## Overview

The CRUD layer handles direct database operations using SQLAlchemy sessions.

Current CRUD modules include:

* `category`
* `product_type`
* `product`
* `store`
* `vendor`
* `compartment`
* `inventory`
* `purchase`
* `purchase_item`
* `bill`
* `bill_item`
* `product_suggestion`
* `category_suggestion`
* `user`
* `user_session`

## Current Responsibilities

CRUD modules are responsible for:

* row creation
* list and detail reads
* updates
* deletes or soft deletes
* direct query composition

They are not responsible for:

* HTTP handling
* route-level error responses
* Redis cache invalidation
* token generation

## Product Type CRUD

Current product-type CRUD supports:

* create
* get all active rows
* get by ID
* get by category
* update
* soft delete

## Product CRUD

Product CRUD handles actual sellable products with:

* `name`
* `barcode`
* `unit`
* `product_type_id`

It also supports product search with inventory totals.

## Inventory CRUD

Inventory CRUD supports:

* list all inventory
* get by store
* get by store and status
* get by ID
* create-or-increment behavior
* update
* delete

## Auth CRUD

Auth-related CRUD supports:

* user creation
* user lookup by email
* session creation
* refresh-token session lookup
* refresh-token session revocation

## Soft Delete Strategy

Soft delete is currently used for:

* category
* product type
* product
* store
* vendor

Hard delete or direct delete behavior is currently used for:

* inventory
* compartment
* transactional rows
* suggestions
* auth session cleanup through state changes
