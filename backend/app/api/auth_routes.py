import secrets
from datetime import datetime, timedelta, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.auth.auth import create_access_token, get_current_user
from app.mcp_server.mcp_auth import hash_mcp_token
from app.models.models import User, McpToken
from app.schemas.schemas import (
    UserRegister, UserResponse, TokenResponse,
    McpTokenCreate, McpTokenResponse, McpTokenCreatedResponse,
)
from app.services.services import register_user, authenticate_user, log_activity

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    try:
        user = register_user(db, name=payload.name, email=payload.email, password=payload.password)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    token = create_access_token({"sub": user.id})
    log_activity(db, user_id=user.id, action="User registered", source="Dashboard",
                 entity_type="User", entity_id=user.id)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, email=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": user.id})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


@router.post("/mcp-tokens", response_model=McpTokenCreatedResponse, status_code=status.HTTP_201_CREATED)
def create_mcp_token(
    payload: McpTokenCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raw_token = f"sp_mcp_{secrets.token_urlsafe(32)}"
    record = McpToken(
        user_id=current_user.id,
        name=payload.name,
        token_hash=hash_mcp_token(raw_token),
        token_prefix=raw_token[:14],
        expires_at=datetime.now(timezone.utc) + timedelta(days=payload.expires_days),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    log_activity(db, user_id=current_user.id, action="MCP token created", source="Dashboard",
                 entity_type="McpToken", entity_id=record.id, details=record.name)
    return McpTokenCreatedResponse(
        id=record.id,
        name=record.name,
        token_prefix=record.token_prefix,
        is_revoked=record.is_revoked,
        expires_at=record.expires_at,
        last_used_at=record.last_used_at,
        created_at=record.created_at,
        raw_token=raw_token,
    )


@router.get("/mcp-tokens", response_model=List[McpTokenResponse])
def list_mcp_tokens(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tokens = (
        db.query(McpToken)
        .filter(McpToken.user_id == current_user.id)
        .order_by(McpToken.created_at.desc())
        .all()
    )
    return [McpTokenResponse.model_validate(t) for t in tokens]


@router.delete("/mcp-tokens/{token_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_mcp_token(
    token_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    record = db.query(McpToken).filter(McpToken.id == token_id, McpToken.user_id == current_user.id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token not found")
    record.is_revoked = True
    db.commit()
    log_activity(db, user_id=current_user.id, action="MCP token revoked", source="Dashboard",
                 entity_type="McpToken", entity_id=record.id, details=record.name)
