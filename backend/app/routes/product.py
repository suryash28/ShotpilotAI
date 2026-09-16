import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.product import Product
from backend.app.models.category import Category
from backend.app.models.review import Review
from backend.app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductListResponse
)
from backend.app.core.security import require_admin


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


def build_product_response(product: Product, db: Session):
    average_rating = db.query(func.avg(Review.rating)).filter(
        Review.product_id == product.id
    ).scalar()

    review_count = db.query(func.count(Review.id)).filter(
        Review.product_id == product.id
    ).scalar()

    return ProductResponse(
        id=product.id,
        name=product.name,
        description=product.description,
        price=product.price,
        category_id=product.category_id,
        average_rating=round(float(average_rating), 2)
        if average_rating
        else 0.0,
        review_count=review_count or 0
    )


# =========================
# GET ALL PRODUCTS
# =========================

@router.get("/", response_model=ProductListResponse)
def get_products(
    search: str | None = Query(
        default=None,
        description="Search by product name or description"
    ),

    category_id: int | None = Query(
        default=None,
        description="Filter by category"
    ),

    min_price: float | None = Query(
        default=None,
        ge=0,
        description="Minimum price"
    ),

    max_price: float | None = Query(
        default=None,
        ge=0,
        description="Maximum price"
    ),

    min_rating: float | None = Query(
        default=None,
        ge=0,
        le=5,
        description="Minimum average rating"
    ),

    sort_by: str = Query(
        default="id",
        description="Sort by id, name or price"
    ),

    sort_order: str = Query(
        default="asc",
        description="Sort order: asc or desc"
    ),

    page: int = Query(
        default=1,
        ge=1,
        description="Page number"
    ),

    limit: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Products per page"
    ),

    db: Session = Depends(get_db)
):
    # =========================
    # VALIDATION
    # =========================

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(
                status_code=400,
                detail="min_price cannot be greater than max_price"
            )

    allowed_sort_fields = ["id", "name", "price"]

    if sort_by not in allowed_sort_fields:
        raise HTTPException(
            status_code=400,
            detail="sort_by must be id, name or price"
        )

    if sort_order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="sort_order must be asc or desc"
        )

    # =========================
    # BASE QUERY
    # =========================

    query = db.query(Product)

    # =========================
    # SEARCH
    # =========================

    if search:
        search_term = f"%{search.strip()}%"

        query = query.filter(
            or_(
                Product.name.ilike(search_term),
                Product.description.ilike(search_term)
            )
        )

    # =========================
    # CATEGORY FILTER
    # =========================

    if category_id is not None:

        category = db.query(Category).filter(
            Category.id == category_id
        ).first()

        if not category:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

        query = query.filter(
            Product.category_id == category_id
        )

    # =========================
    # PRICE FILTER
    # =========================

    if min_price is not None:
        query = query.filter(
            Product.price >= min_price
        )

    if max_price is not None:
        query = query.filter(
            Product.price <= max_price
        )

    # =========================
    # RATING FILTER
    # =========================

    if min_rating is not None:

        query = query.outerjoin(
            Review,
            Review.product_id == Product.id
        ).group_by(
            Product.id
        ).having(
            func.coalesce(
                func.avg(Review.rating),
                0
            ) >= min_rating
        )

    # =========================
    # TOTAL COUNT
    # =========================

    count_query = query.order_by(None).subquery()

    total = db.query(
        func.count()
    ).select_from(
        count_query
    ).scalar()

    total = total or 0

    # =========================
    # SORTING
    # =========================

    sort_column = getattr(
        Product,
        sort_by
    )

    if sort_order == "desc":
        query = query.order_by(
            sort_column.desc()
        )
    else:
        query = query.order_by(
            sort_column.asc()
        )

    # =========================
    # PAGINATION
    # =========================

    offset = (page - 1) * limit

    products = query.offset(
        offset
    ).limit(
        limit
    ).all()

    # =========================
    # TOTAL PAGES
    # =========================

    pages = math.ceil(
        total / limit
    ) if total > 0 else 0

    # =========================
    # RESPONSE
    # =========================

    return ProductListResponse(
        items=[
            build_product_response(
                product,
                db
            )
            for product in products
        ],
        page=page,
        limit=limit,
        total=total,
        pages=pages
    )


# =========================
# GET SINGLE PRODUCT
# =========================

@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def get_product(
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

    return build_product_response(
        product,
        db
    )


# =========================
# CREATE PRODUCT
# ADMIN ONLY
# =========================

@router.post(
    "/",
    response_model=ProductResponse
)
def create_product(
    product_data: ProductCreate,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):

    if not product_data.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Product name cannot be empty"
        )

    if product_data.price < 0:
        raise HTTPException(
            status_code=400,
            detail="Product price cannot be negative"
        )

    category = db.query(Category).filter(
        Category.id == product_data.category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    new_product = Product(
        name=product_data.name.strip(),
        description=product_data.description,
        price=product_data.price,
        category_id=product_data.category_id
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return build_product_response(
        new_product,
        db
    )


# =========================
# UPDATE PRODUCT
# ADMIN ONLY
# =========================

@router.put(
    "/{product_id}",
    response_model=ProductResponse
)
def update_product(
    product_id: int,
    product_data: ProductCreate,
    current_user=Depends(require_admin),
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

    if not product_data.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Product name cannot be empty"
        )

    if product_data.price < 0:
        raise HTTPException(
            status_code=400,
            detail="Product price cannot be negative"
        )

    category = db.query(Category).filter(
        Category.id == product_data.category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    product.name = product_data.name.strip()
    product.description = product_data.description
    product.price = product_data.price
    product.category_id = product_data.category_id

    db.commit()
    db.refresh(product)

    return build_product_response(
        product,
        db
    )


# =========================
# DELETE PRODUCT
# ADMIN ONLY
# =========================

@router.delete(
    "/{product_id}"
)
def delete_product(
    product_id: int,
    current_user=Depends(require_admin),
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

    db.delete(product)
    db.commit()

    return {
        "message": "Product deleted successfully"
    }