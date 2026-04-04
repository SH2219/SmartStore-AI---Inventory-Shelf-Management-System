# 🧠 SmartStore AI - GenAI Powered Inventory & Shelf Management System

An intelligent retail management system that combines inventory tracking, billing, and **GenAI-powered insights** to optimize shelf utilization and stock management.

---

## 🚀 Overview

SmartStore AI is designed to solve real-world retail challenges such as inefficient inventory tracking, poor shelf utilization, and lack of data-driven decision-making.

The system enables:

* 📦 Real-time inventory tracking
* 🧠 GenAI-based recommendations
* 📷 Barcode-based product scanning
* 💰 Integrated billing system
* 📊 Sales analytics and insights

---

## 🎯 Problem Statement

Retail stores often face:

* Manual inventory tracking
* Overstocking and stockouts
* Inefficient shelf space utilization

This project provides a smart solution using automation and Generative AI.

---

## 🏗️ Tech Stack

### Frontend

* React
* Redux

### Backend

* FastAPI (Python)

### Database

* PostgreSQL

### Caching / Queue

* Redis

### 🤖 AI / GenAI

* OpenAI API (or similar LLM)
* Python (prompt engineering)
* Rule-based + AI hybrid approach

---

## 🧩 System Architecture

* Frontend communicates with FastAPI backend via REST APIs
* Backend handles business logic and GenAI processing
* PostgreSQL stores structured data
* Redis is used for caching and performance

---

## 🤖 GenAI Integration

This system integrates Generative AI to enhance decision-making in retail operations.

### 🔹 Use Cases

* **Shelf Optimization Suggestions**

  * Suggests how products should be distributed across compartments based on capacity and demand

* **Inventory Insights**

  * Provides recommendations such as:

    * "Restock 50 units of milk"
    * "Reduce stock of slow-moving items"

* **Natural Language Queries (Future Scope)**

  * Example:

    * "Which products are running low?"
    * "What should I restock this week?"

---

### 🔹 Approach

* Uses LLM APIs (e.g., OpenAI or similar)
* Combines structured data (inventory, sales) with prompts
* Generates actionable insights for store owners

---

### 🔹 Note

GenAI is used for **decision support and recommendations**, not as a fully autonomous system.

---

## 🗄️ Database Design

### Core Tables:

* Category
* Product
* Store
* Compartment
* Inventory ⭐ (core table)
* Vendor
* Bill
* Bill Items

### Key Concept:

The **Inventory table acts as the central bridge** connecting products, stores, and compartments.

---

## 🔄 System Flow

### 📥 Stock Entry

1. Scan barcode
2. Identify product
3. Assign compartment
4. Update inventory

---

### 🛒 Billing

1. Scan product
2. Add to cart
3. Generate bill
4. Deduct inventory

---

### 🤖 AI Processing

1. Analyze inventory + sales data
2. Generate recommendations
3. Suggest:

   * Shelf placement
   * Reorder quantity

---

## 🔄 Features

### 📦 Inventory Management

* Track product quantity per store and shelf
* Real-time updates

### 🛒 Billing System

* Barcode-based product scanning
* Automatic inventory deduction

### 🧠 AI Recommendations

* Smart shelf placement
* Demand prediction insights

### 📊 Analytics Dashboard

* Sales trends
* Low stock alerts
* Fast/slow moving products

---

## 📁 Project Structure

```bash
smartstore-ai/
│
├── backend/
├── frontend/
├── docs/
└── README.md
```

---

## ⚙️ Setup Instructions

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm start
```

---

## 📚 Documentation

Detailed documentation is available in the `docs/` folder:

- Problem Statement  
- System Design  
- Database Design  
- API Design  
- GenAI Design  
- Setup Guide  
