from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.auth.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import OrderResponse, OrderDetailResponse, OrderStatusUpdate
from app.services.services import get_orders, get_order_by_id, update_order_status, log_activity

router = APIRouter(prefix="/api/orders", tags=["Orders"])


@router.get("", response_model=List[OrderResponse])
def list_orders(
    store_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    orders = get_orders(db, user_id=current_user.id, store_id=store_id,
                        status_filter=status_filter, search=search)
    return [OrderResponse.model_validate(o) for o in orders]


@router.get("/{order_id}", response_model=OrderDetailResponse)
def get_order(order_id: str, db: Session = Depends(get_db),
              current_user: User = Depends(get_current_user)):
    order = get_order_by_id(db, order_id, current_user.id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return OrderDetailResponse.model_validate(order)


@router.put("/{order_id}/status", response_model=OrderResponse)
def update_status(order_id: str, payload: OrderStatusUpdate,
                  db: Session = Depends(get_db),
                  current_user: User = Depends(get_current_user)):
    try:
        order = update_order_status(db, order_id=order_id, user_id=current_user.id,
                                    new_status=payload.status)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    log_activity(db, user_id=current_user.id, action="Order status updated", source="Dashboard",
                 entity_type="Order", entity_id=order.id,
                 details=f"{order.order_number} → {payload.status}")
    return OrderResponse.model_validate(order)
