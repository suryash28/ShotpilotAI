from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.review import Review
from backend.app.models.product import Product
from backend.app.models.order import Order
from backend.app.models.order_item import OrderItem
from backend.app.models.user import User
from backend.app.models.product_variant import ProductVariant

from backend.app.schemas.review import (
    ReviewCreate,
    ReviewResponse
)

from backend.app.core.security import (
    get_current_user,
    require_admin
)


router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)


# =========================
# CREATE REVIEW
# =========================

@router.post(
    "/",
    response_model=ReviewResponse
)
def create_review(
    review_data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check product
    product = db.query(Product).filter(
        Product.id == review_data.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Check if user already reviewed this product
    existing_review = db.query(Review).filter(
        Review.user_id == current_user.id,
        Review.product_id == review_data.product_id
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=400,
            detail="You have already reviewed this product"
        )

    # Find delivered order containing this product
    delivered_orders = db.query(Order).filter(
        Order.customer_id == str(current_user.id),
        Order.status == "delivered"
    ).all()

    purchased = False

    for order in delivered_orders:

        order_item = db.query(OrderItem).filter(
            OrderItem.order_id == order.id
        ).join(
            ProductVariant,
            ProductVariant.id == OrderItem.product_variant_id
        ).filter(
            ProductVariant.product_id == review_data.product_id
        ).first()

        if order_item:
            purchased = True
            break

    if not purchased:
        raise HTTPException(
            status_code=403,
            detail="You can review only products you have purchased"
        )

    new_review = Review(
        user_id=current_user.id,
        product_id=review_data.product_id,
        rating=review_data.rating,
        comment=review_data.comment
    )

    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    return new_review


# =========================
# GET PRODUCT REVIEWS
# =========================

@router.get(
    "/product/{product_id}",
    response_model=list[ReviewResponse]
)
def get_product_reviews(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return db.query(Review).filter(
        Review.product_id == product_id
    ).all()


# =========================
# GET MY REVIEWS
# =========================

@router.get(
    "/my",
    response_model=list[ReviewResponse]
)
def get_my_reviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Review).filter(
        Review.user_id == current_user.id
    ).all()


# =========================
# UPDATE MY REVIEW
# =========================

@router.put(
    "/{review_id}",
    response_model=ReviewResponse
)
def update_review(
    review_id: int,
    review_data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    review = db.query(Review).filter(
        Review.id == review_id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    if review.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only update your own review"
        )

    if review.product_id != review_data.product_id:
        raise HTTPException(
            status_code=400,
            detail="Product cannot be changed"
        )

    review.rating = review_data.rating
    review.comment = review_data.comment

    db.commit()
    db.refresh(review)

    return review


# =========================
# DELETE REVIEW
# =========================

@router.delete("/{review_id}")
def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    review = db.query(Review).filter(
        Review.id == review_id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    if (
        review.user_id != current_user.id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only delete your own review"
        )

    db.delete(review)
    db.commit()

    return {
        "message": "Review deleted successfully"
    }


# =========================
# ADMIN - GET ALL REVIEWS
# =========================

@router.get(
    "/admin/all",
    response_model=list[ReviewResponse]
)
def get_all_reviews(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    return db.query(Review).all()