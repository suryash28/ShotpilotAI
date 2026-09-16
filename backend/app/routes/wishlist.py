from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.app.database import get_db
from backend.app.models.wishlist import Wishlist
from backend.app.models.product import Product
from backend.app.models.review import Review
from backend.app.models.user import User

from backend.app.schemas.wishlist import (
    WishlistCreate,
    WishlistResponse,
    WishlistDetailResponse
)

from backend.app.core.security import get_current_user


router = APIRouter(
    prefix="/wishlist",
    tags=["Wishlist"]
)


# =========================
# ADD PRODUCT TO WISHLIST
# =========================

@router.post(
    "/",
    response_model=WishlistResponse
)
def add_to_wishlist(
    wishlist_data: WishlistCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.id == wishlist_data.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    existing_item = db.query(Wishlist).filter(
        Wishlist.user_id == current_user.id,
        Wishlist.product_id == wishlist_data.product_id
    ).first()

    if existing_item:
        raise HTTPException(
            status_code=400,
            detail="Product already exists in wishlist"
        )

    wishlist_item = Wishlist(
        user_id=current_user.id,
        product_id=wishlist_data.product_id
    )

    db.add(wishlist_item)
    db.commit()
    db.refresh(wishlist_item)

    return wishlist_item


# =========================
# GET MY WISHLIST
# =========================

@router.get(
    "/",
    response_model=list[WishlistDetailResponse]
)
def get_my_wishlist(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    wishlist_items = db.query(Wishlist).filter(
        Wishlist.user_id == current_user.id
    ).all()

    result = []

    for item in wishlist_items:

        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()

        if not product:
            continue

        average_rating = db.query(
            func.avg(Review.rating)
        ).filter(
            Review.product_id == product.id
        ).scalar()

        review_count = db.query(
            func.count(Review.id)
        ).filter(
            Review.product_id == product.id
        ).scalar()

        result.append(
            WishlistDetailResponse(
                id=item.id,
                user_id=item.user_id,
                product_id=item.product_id,
                product_name=product.name,
                price=float(product.price),
                average_rating=round(
                    float(average_rating), 2
                ) if average_rating else 0.0,
                review_count=review_count or 0
            )
        )

    return result


# =========================
# REMOVE PRODUCT
# =========================

@router.delete("/{product_id}")
def remove_from_wishlist(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    wishlist_item = db.query(Wishlist).filter(
        Wishlist.user_id == current_user.id,
        Wishlist.product_id == product_id
    ).first()

    if not wishlist_item:
        raise HTTPException(
            status_code=404,
            detail="Product not found in wishlist"
        )

    db.delete(wishlist_item)
    db.commit()

    return {
        "message": "Product removed from wishlist"
    }