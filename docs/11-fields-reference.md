# SmartStore AI - Fields Reference

## Overview

This document summarizes the main fields currently used by backend schemas and core models.

## Auth Fields

### User

* `id`
* `email`
* `full_name`
* `password_hash`
* `role`
* `is_active`
* `created_at`

### Register Request

* `email`
* `full_name`
* `password`
* `role`

### Login Request

* `email`
* `password`

### Token Fields

* `access_token`
* `refresh_token`
* `token_type`

### Refresh / Logout Request

* `refresh_token`

### User Session

* `id`
* `user_id`
* `refresh_token_hash`
* `expires_at`
* `is_revoked`
* `created_at`

## Category Fields

* `id`
* `name`
* `is_deleted`

## Product Type Fields

* `id`
* `name`
* `is_deleted`

## Product Fields

### Core Product

* `id`
* `name`
* `barcode`
* `unit`
* `product_type_id`
* `is_deleted`

### Product Search Response

* `id`
* `name`
* `barcode`
* `unit`
* `product_type_id`
* `product_type_name`
* `total_inventory`
* `allocated_inventory`
* `unallocated_inventory`

## Store Fields

* `id`
* `name`
* `location`
* `is_deleted`

## Vendor Fields

* `id`
* `name`
* `contact`
* `is_deleted`

## Compartment Fields

* `id`
* `name`
* `capacity`
* `store_id`

## Inventory Fields

* `id`
* `store_id`
* `product_id`
* `compartment_id`
* `quantity`
* `status`
* `updated_at`

`status` currently uses:

* `allocated`
* `unallocated`

## Purchase Fields

### Purchase

* `id`
* `store_id`
* `vendor_id`
* `created_at`

### Purchase Item

* `id`
* `purchase_id`
* `product_id`
* `quantity`
* `cost_price`

## Bill Fields

### Bill

* `id`
* `store_id`
* `created_at`

### Bill Item

* `id`
* `bill_id`
* `product_id`
* `quantity`
* `price`

## Suggestion Fields

### Product Suggestion

* `id`
* `name`
* `barcode`
* `suggested_by`

### Category Suggestion

* `id`
* `name`
* `suggested_by`

## Mapping Fields

### Category Product Type Mapping

* `id`
* `category_id`
* `product_type_id`

## Frontend-Critical Backend Fields

These are the fields a future frontend would most likely need first:

* `email`
* `password`
* `full_name`
* `role`
* `name`
* `barcode`
* `unit`
* `product_type_id`
* `store_id`
* `vendor_id`
* `compartment_id`
* `capacity`
* `quantity`
* `status`
* `cost_price`
* `price`
