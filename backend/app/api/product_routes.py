from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.auth.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.services.services import (
    create_product, get_products, get_product_by_id,
    update_product, delete_product, update_inventory, log_activity,
)

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create(payload: ProductCreate, db: Session = Depends(get_db),
           current_user: User = Depends(get_current_user)):
    try:
        product = create_product(
            db, user_id=current_user.id, store_id=payload.store_id,
            name=payload.name, description=payload.description,
            category=payload.category, price=payload.price,
            stock_quantity=payload.stock_quantity, image_url=payload.image_url,
            sku=payload.sku,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    log_activity(db, user_id=current_user.id, action="Product created", source="Dashboard",
                 entity_type="Product", entity_id=product.id, details=product.name)
    return ProductResponse.model_validate(product)


@router.get("", response_model=List[ProductResponse])
def list_products(
    store_id: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_dir: str = Query("desc"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    products = get_products(
        db, user_id=current_user.id, store_id=store_id,
        category=category, search=search, sort_by=sort_by, sort_dir=sort_dir,
    )
    return [ProductResponse.model_validate(p) for p in products]


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: str, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    product = get_product_by_id(db, product_id, current_user.id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return ProductResponse.model_validate(product)


@router.put("/{product_id}", response_model=ProductResponse)
def update(product_id: str, payload: ProductUpdate, db: Session = Depends(get_db),
           current_user: User = Depends(get_current_user)):
    try:
        product = update_product(
            db, product_id=product_id, user_id=current_user.id,
            **payload.model_dump(exclude_unset=True),
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    log_activity(db, user_id=current_user.id, action="Product updated", source="Dashboard",
                 entity_type="Product", entity_id=product.id, details=product.name)
    return ProductResponse.model_validate(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(product_id: str, db: Session = Depends(get_db),
           current_user: User = Depends(get_current_user)):
    product = get_product_by_id(db, product_id, current_user.id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    product_name = product.name
    deleted = delete_product(db, product_id, current_user.id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    log_activity(db, user_id=current_user.id, action="Product deleted", source="Dashboard",
                 entity_type="Product", entity_id=product_id, details=product_name)


@router.put("/{product_id}/inventory", response_model=ProductResponse)
def set_inventory(product_id: str, payload: dict, db: Session = Depends(get_db),
                  current_user: User = Depends(get_current_user)):
    stock_quantity = payload.get("stock_quantity")
    if stock_quantity is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="stock_quantity is required")
    try:
        product = update_inventory(db, product_id=product_id, user_id=current_user.id,
                                   stock_quantity=stock_quantity)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    log_activity(db, user_id=current_user.id, action="Inventory updated", source="Dashboard",
                 entity_type="Product", entity_id=product.id,
                 details=f"{product.name}: stock set to {stock_quantity}")
    return ProductResponse.model_validate(product)
