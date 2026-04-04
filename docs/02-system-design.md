# 🏗️ System Design

## Overview

The system is a full-stack application consisting of:

* Frontend (React + Redux)
* Backend (FastAPI)
* Database (PostgreSQL)
* Cache (Redis)
* GenAI Layer (LLM APIs)

## High-Level Flow

1. User interacts with frontend
2. API calls go to FastAPI backend
3. Backend processes logic + GenAI
4. Data stored in PostgreSQL
5. Redis used for caching

## Key Modules

* Inventory Management
* Billing System
* AI Recommendation Engine
* Analytics Dashboard

## ⚡ Redis Integration

Redis is used as an in-memory data store to improve system performance, reduce database load, and enable real-time features.

---

### 🔹 Why Redis?

* Faster data access compared to PostgreSQL
* Reduces repeated database queries
* Supports caching and background job queues
* Improves response time for frequently accessed data

---

## 🧩 Use Cases in This System

### 1. Inventory Caching

Frequently accessed inventory data is cached in Redis.

Example:
inventory:store_{store_id}

This avoids repeated database queries for dashboard views.

---

### 2. Product Lookup (Barcode Scan)

Product details are cached using barcode as key.

Example:
product:barcode_{barcode}

This ensures instant response during billing.

---

### 3. AI Recommendation Caching

GenAI-generated recommendations are stored temporarily.

Example:
ai:recommendation:store_{store_id}

This reduces repeated AI calls and improves performance.

---

### 4. Real-Time Dashboard Metrics

Store metrics such as daily sales or low stock alerts.

Example:
metrics:sales_today
metrics:low_stock

---

### 5. Background Job Queue

Redis is used as a queue for asynchronous processing.

Use cases:

* AI recommendation generation
* Report generation
* Data aggregation

---

## 🔄 Data Flow with Redis

1. Client sends request to backend
2. Backend checks Redis cache
3. If data exists → return from Redis
4. If not → fetch from PostgreSQL
5. Store result in Redis for future use

---

## ⚠️ Important Notes

* Redis is used only for temporary and cached data
* PostgreSQL remains the source of truth
* Cache invalidation is required when inventory updates

---

## 🚀 Benefits

* Reduced API response time
* Lower database load
* Better scalability
* Efficient AI usage
