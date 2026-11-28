from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.auth.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import StoreCreate, StoreUpdate, StoreResponse
from app.services.services import (
    create_store, get_user_stores, get_store_by_id, update_store,
    publish_store, log_activity,
)

router = APIRouter(prefix="/api/stores", tags=["Stores"])


@router.post("", response_model=StoreResponse, status_code=status.HTTP_201_CREATED)
def create(payload: StoreCreate, db: Session = Depends(get_db),
           current_user: User = Depends(get_current_user)):
    store = create_store(
        db, user_id=current_user.id, name=payload.name,
        description=payload.description, logo_url=payload.logo_url,
        primary_color=payload.primary_color,
    )
    log_activity(db, user_id=current_user.id, action="Store created", source="Dashboard",
                 entity_type="Store", entity_id=store.id, details=store.name)
    return StoreResponse.model_validate(store)


@router.get("", response_model=List[StoreResponse])
def list_stores(db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    return [StoreResponse.model_validate(s) for s in get_user_stores(db, current_user.id)]


@router.get("/{store_id}", response_model=StoreResponse)
def get_store(store_id: str, db: Session = Depends(get_db),
              current_user: User = Depends(get_current_user)):
    store = get_store_by_id(db, store_id, current_user.id)
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    return StoreResponse.model_validate(store)


@router.put("/{store_id}", response_model=StoreResponse)
def update(store_id: str, payload: StoreUpdate, db: Session = Depends(get_db),
           current_user: User = Depends(get_current_user)):
    store = update_store(
        db, store_id=store_id, user_id=current_user.id,
        **payload.model_dump(exclude_unset=True),
    )
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    log_activity(db, user_id=current_user.id, action="Store updated", source="Dashboard",
                 entity_type="Store", entity_id=store.id, details=store.name)
    return StoreResponse.model_validate(store)


@router.post("/{store_id}/publish", response_model=StoreResponse)
def publish(store_id: str, db: Session = Depends(get_db),
            current_user: User = Depends(get_current_user)):
    store = publish_store(db, store_id=store_id, user_id=current_user.id, publish=True)
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    log_activity(db, user_id=current_user.id, action="Store published", source="Dashboard",
                 entity_type="Store", entity_id=store.id, details=store.name)
    return StoreResponse.model_validate(store)


@router.post("/{store_id}/unpublish", response_model=StoreResponse)
def unpublish(store_id: str, db: Session = Depends(get_db),
              current_user: User = Depends(get_current_user)):
    store = publish_store(db, store_id=store_id, user_id=current_user.id, publish=False)
    if not store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Store not found")
    log_activity(db, user_id=current_user.id, action="Store unpublished", source="Dashboard",
                 entity_type="Store", entity_id=store.id, details=store.name)
    return StoreResponse.model_validate(store)
