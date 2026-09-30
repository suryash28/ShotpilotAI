# ShopPilot-AI

# 🛍️ ShopPilot-AI

### Agentic AI-Powered E-Commerce Shopping Assistant

ShopPilot-AI is an intelligent e-commerce platform that combines a traditional shopping system with an **Agentic AI Shopping Assistant**.

Instead of requiring users to manually search, compare, add products to cart, apply coupons, and checkout, the AI agent can understand natural-language requirements and assist the customer throughout the complete shopping workflow.

For example:

> "I need a laptop for programming and machine learning."

The agent searches the product catalog, recommends relevant products, provides product information, checks inventory, adds products to the cart, applies coupons, and requires explicit confirmation before completing checkout.

---

# 🎯 Problem Statement

Traditional e-commerce platforms require users to manually perform multiple steps:

1. Search for a product.
2. Filter and compare products.
3. Check product information.
4. Select a product variant.
5. Check availability.
6. Add the product to cart.
7. Apply coupons.
8. Proceed to checkout.

This becomes difficult for users who know what they want to achieve but do not know which specific product to purchase.

For example:

> "I need an affordable laptop for programming and machine learning."

A traditional website expects the user to search for laptops and manually compare specifications.

ShopPilot-AI solves this problem by providing an **AI shopping agent capable of understanding user intent and executing multiple e-commerce operations through tools.**

---

# 💡 Solution

ShopPilot-AI introduces an **Agentic AI layer** on top of a conventional e-commerce backend.

The AI agent can:

- Understand natural-language shopping requirements.
- Search the product catalog.
- Recommend relevant products.
- Retrieve product details.
- Check inventory.
- Add products to the cart.
- Apply coupons.
- Display cart information.
- Perform checkout after explicit confirmation.
- Reject invalid or unavailable products.
- Prevent unsupported product specifications from being hallucinated.

The system combines:

- FastAPI
- SQLAlchemy
- SQLite
- Streamlit
- LangGraph
- LLM-based tool calling
- Semantic/RAG-based product search
- Authentication and authorization
- AI guardrails

---

# 🏗️ System Architecture

```text
                         ┌───────────────────────┐
                         │        USER           │
                         │                       │
                         │ Natural Language      │
                         │ Shopping Requests     │
                         └───────────┬───────────┘
                                     │
                                     ▼
                    ┌────────────────────────────┐
                    │    STREAMLIT FRONTEND      │
                    │                            │
                    │ Home                       │
                    │ Products                   │
                    │ Product Details            │
                    │ Cart                       │
                    │ Checkout                   │
                    │ AI Shopping Assistant      │
                    └────────────┬───────────────┘
                                 │
                              REST API
                                 │
                                 ▼
                    ┌────────────────────────────┐
                    │      FASTAPI BACKEND       │
                    │                            │
                    │ Authentication             │
                    │ Products                   │
                    │ Categories                 │
                    │ Cart                       │
                    │ Inventory                  │
                    │ Coupons                    │
                    │ Orders                     │
                    │ Reviews                    │
                    │ Wishlist                   │
                    └────────────┬───────────────┘
                                 │
                 ┌───────────────┴────────────────┐
                 │                                │
                 ▼                                ▼
       ┌───────────────────┐           ┌─────────────────────┐
       │   SQLAlchemy ORM  │           │    AI AGENT LAYER   │
       └─────────┬─────────┘           │                     │
                 │                     │ LangGraph           │
                 ▼                     │ Tool Calling        │
       ┌───────────────────┐           │ RAG / Semantic      │
       │    SQLite DB      │           │ Search              │
       │                   │           │ Guardrails          │
       │ Users             │           └──────────┬──────────┘
       │ Products          │                      │
       │ Variants          │                      ▼
       │ Inventory         │           ┌─────────────────────┐
       │ Cart              │           │     AI TOOLS        │
       │ Orders            │           │                     │
       │ Coupons           │           │ Product Search      │
       │ Reviews           │           │ Recommendation      │
       │ Wishlist          │           │ Product Details     │
       └───────────────────┘           │ Inventory Check     │
                                       │ Add to Cart         │
                                       │ Apply Coupon        │
                                       │ Checkout            │
                                       └─────────────────────┘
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


