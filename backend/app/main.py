
from fastapi import FastAPI

# Database
from backend.app.database import Base, engine

# Models - Import all models before create_all()
from backend.app.models.category import Category
from backend.app.models.product import Product
from backend.app.models.product_variant import ProductVariant
from backend.app.models.inventory import Inventory
from backend.app.models.cart import Cart
from backend.app.models.cart_item import CartItem
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.review import Review
from backend.app.models.wishlist import Wishlist
from backend.app.models.coupon import Coupon
from backend.app.models.user import User
from backend.app.models.ai_conversation import AIConversation

# Existing routers
from backend.app.routes.category import router as category_router
from backend.app.routes.product import router as product_router
from backend.app.routes.product_variant import router as product_variant_router
from backend.app.routes.inventory import router as inventory_router
from backend.app.routes.cart import router as cart_router
from backend.app.routes.cart_item import router as cart_item_router
from backend.app.routes.order import router as order_router

from backend.app.routes import auth
from backend.app.routes import review
from backend.app.routes import wishlist
from backend.app.routes import coupon

# AI router
from backend.app.routes import ai


# --------------------------------------------------
# DATABASE TABLE CREATION
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="ShopPilot AI",
    description="Agentic AI E-Commerce Platform",
    version="1.0.0"
)


# --------------------------------------------------
# REGISTER EXISTING ROUTERS
# --------------------------------------------------

app.include_router(category_router)
app.include_router(product_router)
app.include_router(product_variant_router)
app.include_router(inventory_router)
app.include_router(cart_router)
app.include_router(cart_item_router)
app.include_router(order_router)

app.include_router(auth.router)
app.include_router(review.router)
app.include_router(wishlist.router)
app.include_router(coupon.router)


# --------------------------------------------------
# REGISTER AI ROUTER
# --------------------------------------------------

app.include_router(ai.router)


# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to ShopPilot AI 🚀",
        "status": "Backend is running"
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
