# SmartStore AI - Service Layer Documentation

---

# 1. Overview

The **service layer** in SmartStore AI sits between:

```text
API Routes -> Services -> CRUD -> Database Models
```

It is responsible for:

* applying business rules
* orchestrating multiple CRUD calls when needed
* handling caching behavior
* enforcing workflow-specific logic
* preparing data for API responses

In simple words:

* **CRUD** talks to the database
* **Service** decides how the system should behave

---

# 2. Why Service Layer Is Needed

---

## Problem Without Service Layer

If we put all business logic directly inside API routes:

* routes become large and messy
* same logic gets repeated in many places
* caching becomes hard to manage
* workflow logic mixes with request/response code
* future AI integration becomes difficult

---

## Solution

The service layer gives us one place to write:

* business rules
* cache logic
* workflow steps
* entity-specific behavior

This makes the backend easier to maintain and scale.

---

# 3. Architecture Position

---

## Backend Flow

```text
Client -> API -> Schemas -> Services -> CRUD -> Models -> PostgreSQL
```

---

## Responsibility Split

| Layer    | Responsibility |
| -------- | -------------- |
| API      | request/response handling |
| Schemas  | validation and shape of data |
| Services | business logic and flow control |
| CRUD     | database operations |
| Models   | table structure and relationships |

---

# 4. What Service Layer Does In This Project

The SmartStore AI backend is not just plain CRUD.

The service layer is important because this project has:

* soft delete and restore behavior
* Redis caching
* inventory-specific business logic
* store-wise filtering
* future AI-based placement and forecasting needs

So services are used to keep the workflow meaningful instead of just exposing raw database functions.

---

# 5. Current Business Flow

Based on the current project design, the practical system flow is:

1. Store is created
2. Categories and products exist as master data
3. Vendor supplies stock
4. Purchase and purchase items record stock entry
5. Inventory holds stock information inside the store
6. Inventory may be:
   * `unallocated` -> stock has entered the store but is not placed yet
   * `allocated` -> stock has been assigned to a shelf/compartment
7. AI can later analyze:
   * available shelf space
   * category grouping
   * compartment capacity
   * sales trends
   * restock forecasting
8. Billing reduces stock and creates sales history

This is why the service layer matters: it reflects workflow, not only database tables.

---

# 6. Why Each Service Exists

---

## 1. Product Service

File:

`backend/app/services/product_service.py`

### Purpose

Handles product-related business logic.

### Why Needed

Products are master data.
They are reused across:

* inventory
* billing
* purchases
* forecasting

So product service manages:

* product list retrieval
* product lookup by ID
* create/update
* soft delete
* restore
* Redis cache invalidation

### Important Design Decision

Products use **soft delete** because deleting them completely may break historical sales or purchase references.

---

## 2. Category Service

File:

`backend/app/services/category_service.py`

### Purpose

Handles category business logic.

### Why Needed

Categories group products and are important for:

* user selection
* store organization
* AI shelf planning
* reporting and forecasting

### Service Responsibilities

* list categories
* get category by ID
* create/update
* soft delete
* restore
* Redis cache invalidation

### Important Design Decision

Categories are master data, so they also use **soft delete**.

---

## 3. Store Service

File:

`backend/app/services/store_service.py`

### Purpose

Handles store-level business logic.

### Why Needed

Store is the root tenant in your system.
Almost every operational record belongs to a store:

* compartments
* inventory
* bills
* purchases

### Service Responsibilities

* list stores
* get store by ID
* create/update
* soft delete
* restore
* Redis cache invalidation

### Important Design Decision

Store uses soft delete because removing a store permanently can destroy operational history.

---

## 4. Vendor Service

File:

`backend/app/services/vendor_service.py`

### Purpose

Handles supplier-related logic.

### Why Needed

Vendors are part of the stock entry flow:

```text
Vendor -> Purchase -> PurchaseItem -> Inventory
```

### Service Responsibilities

* list vendors
* get vendor by ID
* create/update
* soft delete
* restore
* Redis cache invalidation

### Important Design Decision

Vendor is treated as master data, so soft delete is used.

---

## 5. Compartment Service

File:

`backend/app/services/compartment_service.py`

### Purpose

Handles shelf or storage compartment logic.

### Why Needed

Compartments are physical placement locations inside a store.
They are central to:

* shelf allocation
* capacity planning
* AI placement recommendations

### Service Responsibilities

* list compartments
* get compartment by ID
* create/update
* delete

### Important Design Decision

Compartment uses **hard delete**, not soft delete.
It is structural data, not master history data.

---

## 6. Inventory Service

File:

`backend/app/services/inventory_service.py`

### Purpose

Handles the most important operational data in the system.

### Why Needed

Inventory is the **core bridge table** connecting:

* store
* product
* compartment

It also now supports:

* `unallocated` stock
* `allocated` stock

This directly matches your real workflow:

* stock enters the store first
* then it is assigned to shelves later

### Service Responsibilities

* get all inventory
* get inventory by ID
* get inventory by store
* get inventory by allocation status
* create inventory
* update inventory
* delete inventory
* cache full inventory list
* cache store inventory list
* cache status-based inventory list

### Special Logic

Inventory is not simple CRUD.

Why:

* same stock entry should not create duplicate rows
* unique combinations must be preserved
* stock can exist before shelf placement
* stock can move from unallocated to allocated

### Inventory States

#### `unallocated`

Means stock has entered the store but has not been placed in any compartment yet.

Use case:

* purchase received
* barcode scanned
* stock recorded
* AI or staff has not yet assigned shelf placement

#### `allocated`

Means stock has been assigned to a compartment.

Use case:

* AI decides where product should go
* user confirms shelf placement
* stock is linked to a compartment

### Why This Matters

This design supports future AI features such as:

* shelf optimization
* overflow adjustment
* capacity checking
* stock distribution across compartments

---

## 7. Purchase Service

File:

`backend/app/services/purchase_service.py`

### Purpose

Handles stock entry transaction headers.

### Why Needed

Purchase represents the incoming stock event itself.

Example:

* which store received stock
* which vendor supplied it
* when it was recorded

### Service Responsibilities

* list purchases
* get purchase by ID
* create purchase

### Important Design Decision

Purchase is transactional data, so delete/restore is not used.

---

## 8. Purchase Item Service

File:

`backend/app/services/purchase_item_service.py`

### Purpose

Handles items inside a purchase.

### Why Needed

Purchase is the header.
Purchase item is the line-level stock detail.

Example:

* Product A x 20
* Product B x 35

### Service Responsibilities

* get items by purchase
* get purchase item by ID
* create purchase item

### Important Design Decision

Purchase item supports inventory recording and later allocation logic.

---

## 9. Bill Service

File:

`backend/app/services/bill_service.py`

### Purpose

Handles sale transaction headers.

### Why Needed

Bill is the outgoing stock transaction.

It is required for:

* sales history
* analytics
* demand forecasting
* stock deduction workflows

### Service Responsibilities

* list bills
* get bill by ID
* get bills by store
* create bill

### Important Design Decision

Bills are transactional records, so delete/restore should not be used.

---

## 10. Bill Item Service

File:

`backend/app/services/bill_item_service.py`

### Purpose

Handles line items inside a bill.

### Why Needed

Bill item shows exactly which product was sold, in what quantity, and at what price.

This data is important for:

* analytics
* forecasting
* fast-moving product detection
* slow-moving product detection

### Service Responsibilities

* get items by bill
* get bill item by ID
* create bill item

---

## 11. Product Suggestion Service

File:

`backend/app/services/product_suggestion_service.py`

### Purpose

Stores user-suggested products that do not yet exist in master data.

### Why Needed

This supports future workflow improvements.

Example:

* user scans or types a product not yet defined
* system saves suggestion
* admin later reviews and adds it properly

### Service Responsibilities

* list suggestions
* get suggestion by ID
* create suggestion

---

## 12. Category Suggestion Service

File:

`backend/app/services/category_suggestion_service.py`

### Purpose

Stores user-suggested categories not yet available in master data.

### Why Needed

This helps the system grow as new product groupings appear.

### Service Responsibilities

* list suggestions
* get suggestion by ID
* create suggestion

---

# 7. Service Patterns Used In The Project

---

## 1. Thin Service Pattern

Some services are thin wrappers over CRUD.

Example:

* bill service
* purchase service
* suggestion services

Why:

These modules currently need only light business logic.

---

## 2. Rich Service Pattern

Some services contain more workflow logic.

Example:

* product service
* category service
* store service
* vendor service
* inventory service

Why:

These modules need:

* soft delete handling
* restore logic
* Redis cache invalidation
* workflow-specific rules

---

## 3. Cache-Aware Service Pattern

Redis caching is handled in services, not in CRUD.

Why:

Caching is business behavior, not direct database logic.

This is the correct place because:

* CRUD should stay database-focused
* service knows when data changes
* service can decide when to invalidate cached keys

---

# 8. Service Flow Examples

---

## Example 1: Get Products

```text
API calls get_products_service()
-> service checks Redis cache
-> if cache exists, return cached data
-> else call CRUD get_products()
-> serialize data
-> save to Redis
-> return response
```

### Why This Is Useful

Product list is frequently used.
Caching reduces repeated database reads.

---

## Example 2: Create Product

```text
API sends ProductCreate schema
-> service calls create_product()
-> CRUD writes to DB
-> service clears product cache
-> updated product list is fetched fresh next time
```

### Why Cache Is Cleared

Because old cached data becomes stale once a product is added.

---

## Example 3: Restore Product

```text
API calls restore_product_service(product_id)
-> service finds product directly from model
-> sets is_deleted = False
-> commits DB change
-> clears cache
-> product becomes active again
```

### Why Restore Exists

Master data should not always be permanently removed.

---

## Example 4: Inventory Creation

```text
API sends InventoryCreate
-> service calls create_inventory()
-> CRUD checks whether same inventory row already exists
-> if yes, increment quantity
-> if no, create new row
-> service clears inventory caches
-> response returned
```

### Why This Is Special

Inventory must stay accurate.
Duplicate rows for the same stock situation would break reporting and AI decisions.

---

## Example 5: Unallocated To Allocated Flow

```text
Stock enters store
-> create inventory with status = unallocated
-> compartment_id = None
-> AI evaluates capacity and category placement
-> system updates inventory with status = allocated
-> compartment_id is assigned
```

### Why This Is Important

This matches your real-world workflow better than forcing every stock row to have a shelf immediately.

---

# 9. Why Soft Delete Is Used In Some Services Only

Soft delete is used only where history must be preserved.

### Used For

* product
* category
* store
* vendor

### Why

These are master entities.
Removing them completely can break history and references.

---

### Not Used For

* inventory
* compartment
* bill
* purchase

### Why

These represent operational, structural, or transactional records.
Their handling should follow business correctness, not just reversible deletion.

---

# 10. Why Redis Logic Is In Service Layer

Redis is used for performance optimization.

In this project, service layer handles cache because service knows:

* when list data is requested often
* when cache should be invalidated
* which cache keys are affected by updates

Examples:

* `products`
* `categories`
* `stores`
* `vendors`
* `inventory`
* `inventory:store_{store_id}`
* `inventory:store_{store_id}:status_allocated`
* `inventory:store_{store_id}:status_unallocated`

This keeps CRUD clean and keeps cache policy centralized.

---

# 11. How Service Layer Supports Future AI Features

The current service layer already prepares the project for AI features.

Especially inventory and compartment services can support:

* shelf allocation recommendation
* overflow adjustment recommendation
* compartment balancing
* stock capacity analysis
* future demand prediction
* restock recommendation
* sales forecasting

### Example Future Flow

```text
Purchase created
-> purchase items created
-> inventory created as unallocated
-> AI checks available compartments
-> AI suggests allocation plan
-> user approves or edits plan
-> inventory rows updated to allocated state
-> billing and sales later feed prediction models
```

So the service layer becomes the natural place to plug in AI orchestration later.

---

# 12. Summary Of Service Responsibilities

| Service | Main Need |
| ------- | --------- |
| Product | master product lifecycle + cache + restore |
| Category | category lifecycle + cache + restore |
| Store | tenant lifecycle + cache + restore |
| Vendor | supplier lifecycle + cache + restore |
| Compartment | physical shelf management |
| Inventory | stock state management, allocation flow, cache |
| Purchase | incoming stock transaction header |
| PurchaseItem | incoming stock transaction line items |
| Bill | outgoing sales transaction header |
| BillItem | outgoing sales transaction line items |
| ProductSuggestion | future product expansion |
| CategorySuggestion | future category expansion |

---

# 13. Interview-Friendly Explanation

If someone asks:

**“Why did you add a service layer?”**

You can explain:

> “The service layer handles business logic between the API and CRUD layers. In SmartStore AI, it manages things like soft delete and restore, Redis cache invalidation, inventory allocation rules, and prepares the system for AI-driven shelf planning and forecasting. CRUD remains focused on database operations, while services reflect the real business workflow.”

---

# 14. Conclusion

The service layer in SmartStore AI is important because it turns a collection of tables into a working business system.

It helps the project support:

* clean architecture
* maintainable backend code
* cache-aware performance optimization
* accurate inventory behavior
* master data restoration
* future AI integration

Without the service layer, the code would still perform CRUD.
With the service layer, the backend starts behaving like a real retail workflow engine.

---

# 15. Next Recommended Documentation

After this, the next helpful docs would be:

* API routes documentation
* purchase-to-inventory allocation workflow
* AI recommendation workflow
* billing and stock deduction workflow
* Redis cache key reference

---
