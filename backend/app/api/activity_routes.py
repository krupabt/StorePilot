from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.auth.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import ActivityLogResponse
from app.services.services import get_activity_logs

router = APIRouter(prefix="/api/activity-logs", tags=["Activity Logs"])


@router.get("", response_model=List[ActivityLogResponse])
def list_logs(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logs = get_activity_logs(db, user_id=current_user.id, limit=limit)
    return [ActivityLogResponse.model_validate(log) for log in logs]
