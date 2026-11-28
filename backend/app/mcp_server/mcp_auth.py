import hashlib
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send
from mcp.server.fastmcp import Context

from app.auth.auth import decode_token
from app.config import get_settings
from app.db.database import SessionLocal
from app.models.models import McpToken, User

settings = get_settings()


def hash_mcp_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def resolve_user_from_bearer(token: str, db: Session) -> Optional[User]:
    """Resolve an active User from either a revocable sp_mcp_ token or a signed JWT."""
    if not token:
        return None

    if token.startswith("sp_mcp_"):
        token_hash = hash_mcp_token(token)
        record = db.query(McpToken).filter(McpToken.token_hash == token_hash).first()
        if not record or record.is_revoked:
            return None
        expires_at = record.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at <= datetime.now(timezone.utc):
            return None
        user = db.query(User).filter(User.id == record.user_id, User.is_active == True).first()
        if user:
            record.last_used_at = datetime.now(timezone.utc)
            db.commit()
        return user

    payload = decode_token(token)
    if not payload or not payload.get("sub"):
        return None
    return db.query(User).filter(User.id == payload["sub"], User.is_active == True).first()


def get_authenticated_user(ctx: Context, db: Session) -> User:
    """Extract and validate Bearer token from the MCP HTTP request context."""
    request = getattr(getattr(ctx, "request_context", None), "request", None)
    if request is None:
        raise PermissionError("Missing HTTP request context for MCP authentication")

    auth_header: Optional[str] = request.headers.get("authorization") or request.headers.get("Authorization")
    if not auth_header or not auth_header.lower().startswith("bearer "):
        raise PermissionError("Authentication required: missing Bearer token in Authorization header")

    token = auth_header.split(" ", 1)[1].strip()
    user = resolve_user_from_bearer(token, db)
    if not user:
        raise PermissionError("Invalid, expired, or revoked authentication token")
    return user


class McpAuthMiddleware:
    """ASGI middleware enforcing Bearer auth on /mcp with RFC 9728 WWW-Authenticate on 401."""

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}
        auth_header = headers.get("authorization", "")
        token = auth_header.split(" ", 1)[1].strip() if auth_header.lower().startswith("bearer ") else ""

        db = SessionLocal()
        try:
            user = resolve_user_from_bearer(token, db)
        finally:
            db.close()

        if not user:
            base_url = settings.BACKEND_URL.rstrip("/")
            host = headers.get("host")
            scheme = headers.get("x-forwarded-proto") or scope.get("scheme", "http")
            if host and base_url == "http://localhost:8000":
                base_url = f"{scheme}://{host}"

            res = JSONResponse(
                {"error": "unauthorized", "detail": "Valid Bearer token or OAuth 2.1 authorization required"},
                status_code=401,
                headers={
                    "WWW-Authenticate": (
                        f'Bearer realm="StorePilot MCP", error="invalid_token", '
                        f'resource_metadata="{base_url}/.well-known/oauth-protected-resource"'
                    )
                },
            )
            await res(scope, receive, send)
            return

        await self.app(scope, receive, send)
