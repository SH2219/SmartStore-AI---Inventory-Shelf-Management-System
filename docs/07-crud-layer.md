# 🧠 SmartStore AI – CRUD Layer Documentation

---

# 📌 1. Overview

The CRUD layer in SmartStore AI is responsible for handling all **database operations** using SQLAlchemy.

CRUD stands for:

* **C** → Create
* **R** → Read
* **U** → Update
* **D** → Delete

This layer acts as an **abstraction between API and database**, ensuring clean architecture and maintainability.

---

# 🧱 2. Architecture Position

---

## 🧩 Backend Flow

```text
Client → API Routes → CRUD Layer → Database (Models)
```

---

## 📌 Responsibilities

| Layer   | Responsibility           |
| ------- | ------------------------ |
| API     | Handles request/response |
| CRUD    | DB interaction           |
| Models  | DB structure             |
| Schemas | Validation               |

---

# 🧠 3. Why CRUD Layer is Important

---

## ❌ Without CRUD Layer

* DB logic inside routes ❌
* Hard to maintain ❌
* Code duplication ❌

---

## ✅ With CRUD Layer

* Centralized DB logic ✅
* Reusable functions ✅
* Clean separation ✅

---

# 🔁 4. CRUD Operations Explained

---

## 🟢 CREATE

Creates a new record in DB

### Steps:

1. Convert schema → model
2. Add to session
3. Commit
4. Refresh

---

## 🔵 READ

Fetch data from DB

### Types:

* Get all
* Get by ID
* Filtered queries

---

## 🟡 UPDATE

Modify existing data

### Steps:

1. Fetch record
2. Update fields
3. Commit
4. Refresh

---

## 🔴 DELETE

Two types used:

### 1. Soft Delete

```text
is_deleted = True
```

### 2. Hard Delete

```text
db.delete(obj)
```

---

# 🧠 5. Soft Delete Strategy

---

## ✅ Used For:

* Product
* Category
* Store
* Vendor

---

## ❌ Not Used For:

* Inventory
* Compartment
* Bill
* Purchase

---

## 🎯 Reason

| Type             | Logic                |
| ---------------- | -------------------- |
| Master Data      | Preserve history     |
| Transaction Data | Must remain accurate |
| Structural Data  | Can be removed       |

---

# 🔥 6. Inventory Special Logic

---

Inventory is not simple CRUD.

---

## 🔁 Logic:

```text
If record exists → update quantity  
Else → create new record
```

---

## 🎯 Why?

* Prevent duplicate entries
* Maintain accurate stock

---

# 🧠 7. Key SQLAlchemy Concepts Used

---

## ✅ Session

```python
db: Session
```

👉 Handles DB connection

---

## ✅ Add

```python
db.add(obj)
```

👉 Adds object to session

---

## ✅ Commit

```python
db.commit()
```

👉 Saves to DB

---

## ✅ Refresh

```python
db.refresh(obj)
```

👉 Updates object with DB values

---

## ✅ Query

```python
db.query(Model)
```

👉 Fetch data

---

## ✅ Filter

```python
.filter(Model.id == value)
```

👉 Apply condition

---

# 🧠 8. Standard CRUD Pattern

---

## 🔹 Create

```python
obj = Model(**data)
db.add(obj)
db.commit()
db.refresh(obj)
return obj
```

---

## 🔹 Read

```python
db.query(Model).all()
```

---

## 🔹 Update

```python
obj.field = new_value
db.commit()
```

---

## 🔹 Delete (Soft)

```python
obj.is_deleted = True
db.commit()
```

---

# 🔗 9. CRUD Modules

---

## 📦 Category CRUD

* Create category
* Fetch categories
* Update category
* Soft delete

---

## 📦 Product CRUD

* Create product
* Fetch products
* Update product
* Soft delete

---

## 🏬 Store CRUD

* Create store
* Fetch stores
* Soft delete

---

## 🧱 Compartment CRUD

* Create compartment
* Fetch compartments
* Hard delete

---

## 🔥 Inventory CRUD (CORE)

* Add/update stock
* Fetch inventory
* Hard delete

---

## 🧾 Bill CRUD

* Create bill
* Fetch bills
* No delete

---

## 📦 Purchase CRUD

* Create purchase
* Fetch purchases
* No delete

---

## 🚚 Vendor CRUD

* Create vendor
* Fetch vendors
* Soft delete

---

# 🧠 10. Design Decisions

---

## 🔥 1. Separate CRUD per entity

Why:

* Modular design
* Easy to maintain

---

## 🔥 2. Use Soft Delete

Why:

* Prevent data loss
* Maintain relationships

---

## 🔥 3. No Delete for Financial Data

Why:

* Audit requirements
* Data integrity

---

## 🔥 4. Inventory Custom Logic

Why:

* Avoid duplicate stock entries

---

# 🚀 11. Benefits

---

## ✅ Clean Architecture

Separation of concerns

---

## ✅ Reusability

Same functions used across APIs

---

## ✅ Scalability

Easy to extend

---

## ✅ Maintainability

Centralized logic

---

# 🎤 12. Interview Summary

---

### 💬 Explain in 30 seconds:

> “I implemented a dedicated CRUD layer using SQLAlchemy to abstract database operations from the API. I applied soft delete for master data, avoided deletion for transactional data, and added custom logic in inventory to maintain stock consistency.”

---

# 🎯 13. Conclusion

The CRUD layer ensures:

* Structured DB operations
* Clean separation from API
* Scalable backend design
* Safe and maintainable system

---

# 🚀 Next Steps

* Build API routes
* Add validation rules
* Implement authentication
* Add caching (Redis)

---
