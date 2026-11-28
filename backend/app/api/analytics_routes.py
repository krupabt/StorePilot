from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.database import get_db
from app.auth.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import SalesSummary
from app.services.services import get_sales_summary

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/summary", response_model=SalesSummary)
def summary(
    store_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = get_sales_summary(db, user_id=current_user.id, store_id=store_id)
    return SalesSummary(**data)
