# 🧠 SmartStore AI – Database Design & Models Documentation

---

# 📌 1. Overview

The SmartStore AI system is designed as a **multi-store inventory and shelf management system**.

The database follows a **normalized relational design** using PostgreSQL and SQLAlchemy ORM.

### 🎯 Goals:

* Support multiple stores
* Track inventory accurately
* Handle billing and purchases
* Enable AI-based optimization
* Maintain scalability and clean architecture

---

# 🧱 2. Architecture Principles

---

## ✅ 1. Multi-Tenant Design

Each **Store** acts as a tenant.

All operational data is scoped by:

* `store_id`

---

## ✅ 2. Separation of Concerns

| Type             | Tables                           |
| ---------------- | -------------------------------- |
| Master Data      | Store, Product, Category, Vendor |
| Transaction Data | Inventory, Bill, Purchase        |
| Structural Data  | Compartment                      |

---

## ✅ 3. Normalization

* No redundant data
* Relationships maintained via foreign keys
* Ensures consistency and integrity

---

## ✅ 4. Core Table Concept

👉 **Inventory is the CORE table**

It connects:

* Store
* Product
* Compartment

---

# 🏬 3. Entity Breakdown

---

# 🏬 Store

### Purpose:

Represents a physical store (tenant)

### Why:

* Enables multi-store system
* Data isolation

### Relationships:

* Store → Compartments (1:N)
* Store → Inventory (1:N)
* Store → Bills (1:N)
* Store → Purchases (1:N)

---

# 🗂️ Category

### Purpose:

Classifies products

### Example:

* Grocery
* Medical
* Electronics

### Relationships:

* Category → Products (1:N)

---

# 📦 Product

### Purpose:

Represents global products

### Example:

* Milk
* Laptop
* Bread

### Why:

* Shared across stores
* Identified via barcode

### Relationships:

* Product → Category (N:1)
* Product → Inventory (1:N)

---

# 🧱 Compartment

### Purpose:

Represents shelves inside a store

### Why:

* Enables physical placement tracking
* Used in AI optimization

### Relationships:

* Compartment → Store (N:1)
* Compartment → Inventory (1:N)

---

# 🔥 Inventory (CORE TABLE)

### Purpose:

Tracks stock per store and compartment

### Why:

* Central source of truth
* Drives business logic

### Contains:

* store_id
* product_id
* compartment_id
* quantity

### Relationships:

* Inventory → Store (N:1)
* Inventory → Product (N:1)
* Inventory → Compartment (N:1)

---

# 🧾 Bill

### Purpose:

Represents a sale transaction

### Why:

* Tracks outgoing stock
* Enables sales analytics

### Relationships:

* Bill → Store (N:1)
* Bill → BillItems (1:N)

---

# 🧾 BillItem

### Purpose:

Items inside a bill

### Example:

* Milk x2
* Bread x1

### Relationships:

* BillItem → Bill (N:1)
* BillItem → Product (N:1)

---

# 🚚 Vendor

### Purpose:

Represents suppliers

### Example:

* Distributor
* Wholesaler

---

# 📦 Purchase

### Purpose:

Tracks incoming stock

### Why:

* Records supplier transactions
* Tracks cost price

### Relationships:

* Purchase → Store (N:1)
* Purchase → Vendor (N:1)
* Purchase → PurchaseItems (1:N)

---

# 📦 PurchaseItem

### Purpose:

Items inside a purchase

### Relationships:

* PurchaseItem → Purchase (N:1)
* PurchaseItem → Product (N:1)

---

# 🔗 4. Relationship Summary

---

## 🧩 Core Flow

```
Vendor → Purchase → PurchaseItems → Inventory → Bill → Customer
```

---

## 🏬 Store-Centric Design

```
Store
 ├── Compartment
 ├── Inventory
 ├── Bill → BillItems
 └── Purchase → PurchaseItems
```

---

## 📦 Product Flow

```
Category → Product → Inventory → BillItem / PurchaseItem
```

---

# 🧠 5. Key Design Decisions

---

## 🔥 1. Inventory as Bridge Table

Why:

* Connects store, product, and compartment
* Prevents duplication
* Tracks real-time stock

---

## 🔥 2. Purchase Instead of Direct Vendor Link

Why:

* Tracks quantity, cost, time
* Enables auditing

---

## 🔥 3. Bill as Transaction Layer

Why:

* Separates sales logic from inventory
* Enables analytics

---

## 🔥 4. Compartment for AI

Why:

* Enables shelf optimization
* Allows physical mapping

---

# ⚙️ 6. Constraints & Integrity

---

## ✅ Foreign Keys

Ensure valid relationships

---

## ✅ Unique Constraint (Inventory)

Prevents duplicate:

```
(store_id, product_id, compartment_id)
```

---

## ✅ Cascading Deletes

* Deleting store removes related data
* Maintains clean database

---

# 🚀 7. Scalability Considerations

---

## ✔ Multi-store support

Using `store_id` everywhere

---

## ✔ Future AI Integration

* Placement optimization
* Demand prediction

---

## ✔ Redis Integration

* Cache inventory
* Speed up reads

---

## ✔ Role-Based Access (Future)

* Admin
* Manager
* Staff

---

# 🎤 8. Interview Summary

---

### 💬 Explain in 20 seconds:

> “I designed a normalized relational database where inventory acts as the core bridge between store, product, and compartments. The system supports multi-store architecture, tracks both incoming and outgoing stock through purchase and billing modules, and is extensible for AI-based optimization.”

---

# 🎯 9. Conclusion

This design ensures:

* ✅ Scalability
* ✅ Maintainability
* ✅ Real-world mapping
* ✅ AI readiness
* ✅ Clean architecture

---

# 🚀 Next Steps

* Implement CRUD operations
* Build APIs
* Add authentication
* Integrate AI modules

---
