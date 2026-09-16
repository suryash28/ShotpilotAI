# ShopPilot-AI

ShopPilot-AI is an AI-powered intelligent e-commerce platform designed to combine traditional e-commerce functionality with advanced AI features.

The project is being developed in multiple phases. Currently, Phase 1 focuses on building a strong and scalable e-commerce backend.

---

# 🚀 Project Overview

ShopPilot-AI provides a backend system for managing:

- Categories
- Products
- Product Variants
- Inventory
- Shopping Carts
- Cart Items
- Stock Reservation
- Checkout
- Orders
- Order Status Management
- Order Cancellation
- Inventory Restoration

The backend is built using FastAPI and SQLAlchemy with SQLite as the current database.

---

# 🏗️ Current Project Architecture

```text
ShopPilot-AI
│
├── backend
│   └── app
│       ├── models
│       │   ├── category.py
│       │   ├── product.py
│       │   ├── product_variant.py
│       │   ├── inventory.py
│       │   ├── cart.py
│       │   ├── cart_item.py
│       │   ├── order.py
│       │   └── order_item.py
│       │
│       ├── routes
│       │   ├── category.py
│       │   ├── product.py
│       │   ├── product_variant.py
│       │   ├── inventory.py
│       │   ├── cart.py
│       │   ├── cart_item.py
│       │   └── order.py
│       │
│       ├── schemas
│       │
│       ├── services
│       │
│       ├── database.py
│       └── main.py
│
├── requirements.txt
├── README.md
└── shoppilot.db