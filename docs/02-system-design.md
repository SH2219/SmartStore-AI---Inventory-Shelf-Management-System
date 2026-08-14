# SmartStore AI - System Design

## Overview

The current repository is primarily a backend application.

Implemented parts:

* FastAPI backend
* PostgreSQL persistence through SQLAlchemy
* pgvector extension enabled in PostgreSQL for future semantic retrieval
* Redis caching for selected read paths
* startup seeding for default categories and product types

Placeholder or future parts:

* frontend application
* AI recommendation engine
* analytics dashboards
* background jobs

## Current High-Level Flow

```text
Client
-> FastAPI routes
-> Pydantic validation
-> service layer
-> CRUD layer
-> SQLAlchemy models
-> PostgreSQL
```

Redis is used as a cache for some read-heavy backend flows.

## Current Key Modules

* auth
* categories
* product types
* products
* stores
* vendors
* compartments
* inventory
* purchases and purchase items
* bills and bill items
* category and product suggestions

## Redis Usage In Current Code

Redis is currently used for cache-backed reads in service modules such as:

* categories
* product types
* products
* stores
* vendors
* inventory

Examples of current cache key patterns:

* `categories`
* `product_types`
* `products`
* `stores`
* `vendors`
* `inventory`
* `inventory:store_{store_id}`
* `inventory:store_{store_id}:status_{status}`

## What Is Not Implemented Yet

The current codebase does not implement:

* barcode-specific Redis caches
* AI recommendation caches
* dashboard metric caches
* Redis-backed job queues
* indexed knowledge documents or vector-search API routes

Those are future design possibilities, not current behavior.

## Startup Flow

```text
FastAPI app starts
-> repair legacy schema
-> create tables
-> include API routers
-> seed default categories and product types
```

## Design Notes

* PostgreSQL is the source of truth
* Redis is used only for temporary cached data
* write operations commit through the database, not Redis
* the repo currently contains backend code only
