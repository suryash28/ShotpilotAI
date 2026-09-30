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
ShopPilot-AI/
│
├── backend/
│   └── app/
│       │
│       ├── main.py
│       ├── database.py
│       │
│       ├── core/
│       │   └── security.py
│       │
│       ├── models/
│       │   ├── user.py
│       │   ├── category.py
│       │   ├── product.py
│       │   ├── product_variant.py
│       │   ├── inventory.py
│       │   ├── cart.py
│       │   ├── cart_item.py
│       │   ├── order.py
│       │   ├── order_item.py
│       │   ├── coupon.py
│       │   ├── review.py
│       │   └── wishlist.py
│       │
│       ├── schemas/
│       │   ├── user.py
│       │   ├── product.py
│       │   ├── product_variant.py
│       │   ├── cart.py
│       │   ├── cart_item.py
│       │   ├── order.py
│       │   ├── coupon.py
│       │   └── ...
│       │
│       ├── routes/
│       │   ├── auth.py
│       │   ├── category.py
│       │   ├── product.py
│       │   ├── product_variant.py
│       │   ├── inventory.py
│       │   ├── cart.py
│       │   ├── cart_item.py
│       │   ├── order.py
│       │   ├── coupon.py
│       │   ├── review.py
│       │   └── wishlist.py
│       │
│       └── ai/
│           └── agent/
│               ├── graph.py
│               ├── tools.py
│               ├── prompts.py
│               ├── rag.py
│               ├── guardrails.py
│               ├── test_agent.py
│               ├── test_guardrails.py
│               └── test_agent_evaluation.py
│
├── frontend/
│   └── streamlit_app.py
│
├── data/
│   └── ...
│
├── requirements.txt
├── README.md
└── .env


                         ┌───────────────────────────┐
                         │        USER / CUSTOMER    │
                         │                           │
                         │  Browse Products          │
                         │  Search / Filter          │
                         │  Product Details          │
                         │  Cart                     │
                         │  Checkout                 │
                         │  AI Shopping Assistant    │
                         └─────────────┬─────────────┘
                                       │
                                       ▼
              ┌─────────────────────────────────────────┐
              │          STREAMLIT FRONTEND              │
              │                                         │
              │  ┌──────────┐  ┌──────────┐             │
              │  │ Home     │  │ Products │             │
              │  └──────────┘  └──────────┘             │
              │                                         │
              │  ┌──────────┐  ┌──────────┐             │
              │  │ Cart     │  │ Checkout │             │
              │  └──────────┘  └──────────┘             │
              │                                         │
              │              ┌──────────────────┐       │
              │              │ 🤖 AI Assistant  │       │
              │              │   Floating Chat  │       │
              │              └────────┬─────────┘       │
              └───────────────────────┼─────────────────┘
                                      │ HTTP / REST
                                      ▼
              ┌─────────────────────────────────────────┐
              │              FASTAPI BACKEND             │
              │                                         │
              │  Authentication                         │
              │  Product Management                     │
              │  Category Management                    │
              │  Cart & Cart Items                      │
              │  Inventory                              │
              │  Coupons                                │
              │  Orders                                 │
              │  Reviews                                │
              │  Wishlist                               │
              └───────────────┬─────────────────────────┘
                              │
                ┌─────────────┴──────────────┐
                │                            │
                ▼                            ▼
       ┌──────────────────┐        ┌────────────────────┐
       │   SQLAlchemy ORM │        │    AI AGENT LAYER  │
       └────────┬─────────┘        │                    │
                │                  │ LangGraph          │
                ▼                  │ Tool Calling       │
       ┌──────────────────┐        │ RAG / Semantic     │
       │     SQLite DB    │        │ Search             │
       │                  │        │ Guardrails         │
       │ Users            │        └─────────┬──────────┘
       │ Products         │                  │
       │ Variants         │                  ▼
       │ Categories       │        ┌────────────────────┐
       │ Inventory        │        │     AI TOOLS       │
       │ Cart             │        │                    │
       │ Cart Items       │        │ Product Search     │
       │ Orders           │        │ Recommendations    │
       │ Coupons          │        │ Product Details    │
       │ Reviews          │        │ Inventory Check    │
       │ Wishlist         │        │ Add to Cart        │
       └──────────────────┘        │ Apply Coupon       │
                                   │ Checkout           │
                                   │ Cart Details       │
                                   └─────────┬──────────┘
                                             │
                                             ▼
                                  ┌────────────────────┐
                                  │   LLM / HF MODEL   │
                                  │                    │
                                  │ Natural Language   │
                                  │ Understanding      │
                                  │ Tool Selection     │
                                  └────────────────────┘
