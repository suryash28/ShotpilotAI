from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.category import Category
from backend.app.schemas.category import (
    CategoryCreate,
    CategoryResponse
)
from backend.app.core.security import require_admin


router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


# =========================
# CREATE CATEGORY - ADMIN
# =========================

@router.post(
    "/",
    response_model=CategoryResponse
)
def create_category(
    category: CategoryCreate,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):
    if not category.name or not category.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Category name cannot be empty"
        )

    existing_category = db.query(Category).filter(
        Category.name == category.name.strip()
    ).first()

    if existing_category:
        raise HTTPException(
            status_code=400,
            detail="Category already exists"
        )

    new_category = Category(
        name=category.name.strip(),
        description=category.description
    )

    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return new_category


# =========================
# GET ALL CATEGORIES
# =========================

@router.get(
    "/",
    response_model=list[CategoryResponse]
)
def get_categories(
    db: Session = Depends(get_db)
):
    return db.query(Category).all()


# =========================
# UPDATE CATEGORY - ADMIN
# =========================

@router.put(
    "/{category_id}",
    response_model=CategoryResponse
)
def update_category(
    category_id: int,
    category: CategoryCreate,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):
    existing_category = db.query(Category).filter(
        Category.id == category_id
    ).first()

    if not existing_category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    if not category.name or not category.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Category name cannot be empty"
        )

    duplicate_category = db.query(Category).filter(
        Category.name == category.name.strip(),
        Category.id != category_id
    ).first()

    if duplicate_category:
        raise HTTPException(
            status_code=400,
            detail="Category already exists"
        )

    existing_category.name = category.name.strip()
    existing_category.description = category.description

    db.commit()
    db.refresh(existing_category)

    return existing_category


# =========================
# DELETE CATEGORY - ADMIN
# =========================

@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):
    category = db.query(Category).filter(
        Category.id == category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    db.delete(category)
    db.commit()

    return {
        "message": "Category deleted successfully"
    }