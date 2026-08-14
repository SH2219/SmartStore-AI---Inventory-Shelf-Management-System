# SmartStore AI - Schema Design

## Overview

Schemas define what the current API accepts and returns.

The schema package currently includes:

* auth schemas
* category schemas
* product type schemas
* product schemas
* store schemas
* vendor schemas
* compartment schemas
* inventory schemas
* purchase and purchase-item schemas
* bill and bill-item schemas
* suggestion schemas

## Auth Schemas

Current request schemas:

* `UserRegister`
* `UserLogin`
* `RefreshTokenRequest`
* `LogoutRequest`

Current response schemas:

* `AccessTokenResponse`
* `TokenPairResponse`
* `CurrentUserResponse`

## Category Schema

Create:

* `name`

Response:

* `id`
* `name`

## Product Type Schema

Create:

* `name`

Response:

* `id`
* `name`

## Product Schema

Create:

* `name`
* `barcode`
* `unit`
* `product_type_id`

Response:

* `id`
* `name`
* `barcode`
* `unit`
* `product_type_id`

Search response also includes:

* `product_type_name`
* `total_inventory`
* `allocated_inventory`
* `unallocated_inventory`

## Store Schema

Create:

* `name`
* `location`

Response:

* `id`
* `name`
* `location`

## Vendor Schema

Create:

* `name`
* `contact`

Response:

* `id`
* `name`
* `contact`

## Compartment Schema

Create:

* `name`
* `capacity`
* `store_id`

Response:

* `id`
* `name`
* `capacity`
* `store_id`

## Inventory Schema

Create:

* `store_id`
* `product_id`
* `compartment_id`
* `quantity`
* `status`

Validation behavior:

* `status` is `allocated` or `unallocated`
* allocated inventory must include `compartment_id`
* unallocated inventory clears `compartment_id`

Response:

* `id`
* `store_id`
* `product_id`
* `compartment_id`
* `quantity`
* `status`

## Transaction Schemas

### Purchase

Create:

* `store_id`
* `vendor_id`

Response:

* `id`
* `store_id`
* `vendor_id`
* `created_at`

### Purchase Item

Create:

* `purchase_id`
* `product_id`
* `quantity`
* `cost_price`

Response:

* `id`
* `purchase_id`
* `product_id`
* `quantity`
* `cost_price`

### Bill

Create:

* `store_id`

Response:

* `id`
* `store_id`
* `created_at`

### Bill Item

Create:

* `bill_id`
* `product_id`
* `quantity`
* `price`

Response:

* `id`
* `bill_id`
* `product_id`
* `quantity`
* `price`

## Suggestion Schemas

### Product Suggestion

Create and response fields:

* `name`
* `barcode`
* `suggested_by`

### Category Suggestion

Create and response fields:

* `name`
* `suggested_by`
