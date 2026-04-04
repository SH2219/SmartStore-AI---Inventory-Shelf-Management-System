# 🧠 SmartStore AI – Schema (Pydantic) Design Documentation

---

# 📌 1. Overview

Schemas in SmartStore AI are implemented using **Pydantic** and serve as the **data validation and API contract layer**.

They define:

* What data the API accepts (request)
* What data the API returns (response)

---

# 🧱 2. Why Schemas Are Needed

---

## ❌ Problem Without Schemas

If we directly use database models:

* No input validation ❌
* Risk of invalid data ❌
* Tight coupling between DB and API ❌

---

## ✅ Solution: Schemas

Schemas provide:

* Data validation ✅
* Clear API structure ✅
* Separation of concerns ✅

---

# 🧠 3. Architecture Role

---

## 🧩 Backend Layers

```text
Client → API → Schemas → Service → CRUD → Database (Models)
```

---

## 📌 Responsibilities

| Layer    | Responsibility            |
| -------- | ------------------------- |
| Schemas  | Validate & structure data |
| Models   | Represent DB tables       |
| CRUD     | DB operations             |
| Services | Business logic            |

---

# 🔁 4. Schema Pattern Used

---

We follow a **3-layer schema pattern**:

---

## 🔹 1. Base Schema

Contains common fields

```python
class ProductBase(BaseModel):
    name: str
```

---

## 🔹 2. Create Schema

Used for API input (POST requests)

```python
class ProductCreate(ProductBase):
    pass
```

---

## 🔹 3. Response Schema

Used for API output

```python
class ProductResponse(ProductBase):
    id: int
```

---

## 🎯 Why This Pattern?

* Avoid duplication
* Clean structure
* Easy to scale

---

# 🏬 5. Schema Breakdown

---

# 🗂️ Category Schema

### Purpose:

Defines product categories

### Fields:

* `name`

### Usage:

* Create new category
* Return category list

---

# 📦 Product Schema

### Purpose:

Represents products

### Fields:

* name
* barcode
* unit
* category_id

### Relationship:

* Linked to Category

---

# 🏬 Store Schema

### Purpose:

Represents store (tenant)

### Fields:

* name
* location

---

# 🧱 Compartment Schema

### Purpose:

Represents shelves

### Fields:

* name
* capacity
* store_id

---

# 🔥 Inventory Schema (CORE)

### Purpose:

Tracks stock

### Fields:

* store_id
* product_id
* compartment_id
* quantity

### Why Important:

* Central data flow
* Used in all operations

---

# 🧾 Bill Schema

### Purpose:

Represents sales

### Fields:

* store_id
* created_at

---

# 🧾 BillItem Schema

### Purpose:

Represents items in bill

### Fields:

* bill_id
* product_id
* quantity
* price

---

# 📦 Purchase Schema

### Purpose:

Represents stock entry

### Fields:

* store_id
* vendor_id

---

# 📦 PurchaseItem Schema

### Purpose:

Items inside purchase

### Fields:

* purchase_id
* product_id
* quantity
* cost_price

---

# 🧠 6. Key Design Decisions

---

## 🔥 1. Separate Schemas from Models

Why:

* Avoid exposing DB directly
* Maintain security

---

## 🔥 2. Use Create vs Response

Why:

* Request should not include ID
* Response must include ID

---

## 🔥 3. Use `from_attributes = True`

Why:

* Convert SQLAlchemy → Pydantic
* Simplifies response handling

---

## 🔥 4. No Business Logic in Schemas

Schemas are only for:

* Validation
* Structure

NOT for:

* DB operations
* Logic

---

# ⚙️ 7. Validation Capabilities

Schemas automatically validate:

* Data types (int, str)
* Required fields
* Optional fields

---

## Example:

```json
{
  "name": 123
}
```

❌ Invalid (name must be string)

---

# 🔗 8. Relationship with Models

---

## Mapping

```text
Schema → Model → Database
```

Example:

```text
ProductCreate → Product → products table
```

---

# 🚀 9. Benefits

---

## ✅ Clean API Design

Clear request/response format

---

## ✅ Security

Prevents unwanted data

---

## ✅ Maintainability

Easy to modify fields

---

## ✅ Scalability

Supports large systems

---

# 🎤 10. Interview Summary

---

### 💬 Explain in 20 seconds:

> “I used Pydantic schemas to validate API requests and structure responses. I followed a Base/Create/Response pattern to ensure clean separation from database models and maintain a scalable API design.”

---

# 🎯 11. Conclusion

Schemas ensure:

* ✅ Data validation
* ✅ Clean architecture
* ✅ API consistency
* ✅ Safe data handling

---

# 🚀 Next Steps

* Implement CRUD layer
* Build API endpoints
* Add validation rules
* Integrate authentication

---
