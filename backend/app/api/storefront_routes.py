from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.schemas.schemas import (
    StoreResponse, ProductResponse, OrderPublicResponse, CheckoutRequest, OrderResponse,
)
from app.services.services import (
    get_public_store, get_public_products, get_public_product,
    checkout, get_order_by_token,
)

router = APIRouter(prefix="/api/storefront", tags=["Storefront"])


@router.get("/{slug}", response_model=StoreResponse)
def get_store(slug: str, db: Session = Depends(get_db)):
    store = get_public_store(db, slug)
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    return StoreResponse.model_validate(store)


@router.get("/{slug}/products", response_model=List[ProductResponse])
def list_products(
    slug: str,
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    store = get_public_store(db, slug)
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    products = get_public_products(db, store_id=store.id, category=category, search=search)
    return [ProductResponse.model_validate(p) for p in products]


@router.get("/{slug}/products/{product_id}", response_model=ProductResponse)
def get_product(slug: str, product_id: str, db: Session = Depends(get_db)):
    store = get_public_store(db, slug)
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    product = get_public_product(db, store_id=store.id, product_id=product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return ProductResponse.model_validate(product)


@router.post("/checkout", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def do_checkout(payload: CheckoutRequest, db: Session = Depends(get_db)):
    items = [{"product_id": item.product_id, "quantity": item.quantity} for item in payload.items]
    try:
        order = checkout(
            db,
            store_id=payload.store_id,
            customer_name=payload.customer_name,
            customer_email=payload.customer_email,
            customer_phone=payload.customer_phone,
            delivery_address=payload.delivery_address,
            items=items,
            idempotency_key=payload.idempotency_key,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return OrderResponse.model_validate(order)


@router.get("/orders/{lookup_token}", response_model=OrderPublicResponse)
def track_order(lookup_token: str, db: Session = Depends(get_db)):
    order = get_order_by_token(db, lookup_token)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return OrderPublicResponse.model_validate(order)
