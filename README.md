# 🛍️ ShopPilot-AI

### Agentic AI-Powered E-Commerce Shopping Assistant

[![Live Website](https://img.shields.io/badge/Live%20Website-ShopPilot--AI-success?style=for-the-badge)](http://13.127.196.184)

**🌐 Live Demo:** [http://13.127.196.184](http://13.127.196.184)

ShopPilot-AI is an intelligent e-commerce platform that combines traditional online shopping with an agentic AI shopping assistant. Customers can explore products, manage carts and receive recommendations through natural-language requests.

> Example: “I need a laptop for programming and machine learning.”

## Features

- Natural-language AI shopping assistant
- Semantic product search and recommendations
- Product categories and product details
- Shopping cart and coupon management
- Checkout with explicit user confirmation
- Inventory and order management
- Authentication and authorization
- Reviews and wishlist
- Retrieval-Augmented Generation (RAG)
- AI guardrails and product validation

## Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Nginx |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| Agentic AI | LangGraph, Groq, LLM tool calling |
| Retrieval | FAISS, Sentence Transformers |
| DevOps | Docker, Docker Compose, AWS EC2 |

## Architecture

```text
Customer → React Frontend → Nginx → FastAPI Backend
                                      ├── SQLite Database
                                      └── AI Agent
                                           ├── LangGraph + Groq
                                           └── FAISS Product Search
```

## Project Structure

```text
ShopPilot-AI/
├── backend/
│   ├── app/
│   │   ├── ai/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   └── Dockerfile
├── frontend-react/
│   ├── src/
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Deployment

- Cloud: AWS EC2
- OS: Ubuntu
- Containerization: Docker and Docker Compose
- Web server: Nginx
- Frontend port: 80
- Backend port: 8000

### Live Demo

[Open ShopPilot-AI](http://13.127.196.184)

The application is deployed using the EC2 public IP. The link may change if the public IP changes. HTTPS is not configured for this URL.

## Run with Docker

Create a `.docker.env` file with the required environment variables:

```env
SECRET_KEY=your_secret_key
GROQ_API_KEY=your_groq_api_key
```

Start the application:

```bash
docker compose up -d --build
```

Check status:

```bash
docker compose ps
```

Never commit API keys or secrets to GitHub.

## AI Shopping Workflow

1. Customer submits a natural-language shopping request.
2. The agent interprets the intent.
3. Relevant products are retrieved from the catalog.
4. The agent provides recommendations.
5. The customer can add products to the cart.
6. The agent assists with coupons and checkout.
7. Explicit confirmation is required before checkout.

## Security

- Environment-based secret configuration
- Authentication and authorization
- Input validation and AI guardrails
- Explicit confirmation before checkout

## Future Improvements

- HTTPS and custom domain
- Expanded product catalog and images
- Cloud-based persistent database
- Improved AI recommendations
- Production monitoring and logging

---

**ShopPilot-AI — Making online shopping smarter with Agentic AI.**
