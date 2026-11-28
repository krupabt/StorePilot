import json
import base64
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode
from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Optional

from app.config import get_settings
from app.db.database import get_db
from app.auth.auth import create_access_token
from app.models.models import OAuthClient, OAuthCode
from app.services.services import authenticate_user, log_activity

router = APIRouter(tags=["MCP OAuth 2.1"])
settings = get_settings()


def _base_url(request: Request) -> str:
    if settings.BACKEND_URL and settings.BACKEND_URL != "http://localhost:8000":
        return settings.BACKEND_URL.rstrip("/")
    return str(request.base_url).rstrip("/")


@router.get("/.well-known/oauth-protected-resource")
@router.get("/.well-known/oauth-protected-resource/mcp")
def protected_resource_metadata(request: Request):
    base = _base_url(request)
    return {
        "resource": f"{base}/mcp/",
        "authorization_servers": [base],
        "bearer_methods_supported": ["header"],
        "scopes_supported": ["mcp:tools"],
    }


@router.get("/.well-known/oauth-authorization-server")
def authorization_server_metadata(request: Request):
    base = _base_url(request)
    return {
        "issuer": base,
        "authorization_endpoint": f"{base}/oauth/authorize",
        "token_endpoint": f"{base}/oauth/token",
        "registration_endpoint": f"{base}/oauth/register",
        "response_types_supported": ["code"],
        "grant_types_supported": ["authorization_code"],
        "code_challenge_methods_supported": ["S256"],
        "token_endpoint_auth_methods_supported": ["none"],
        "scopes_supported": ["mcp:tools"],
    }


class ClientRegistrationRequest(BaseModel):
    client_name: Optional[str] = "Claude MCP Client"
    redirect_uris: List[str]


@router.post("/oauth/register", status_code=status.HTTP_201_CREATED)
def register_client(payload: ClientRegistrationRequest, db: Session = Depends(get_db)):
    if not payload.redirect_uris:
        raise HTTPException(status_code=400, detail="redirect_uris is required")
    client = OAuthClient(
        client_name=payload.client_name or "Claude MCP Client",
        redirect_uris=json.dumps(payload.redirect_uris),
    )
    db.add(client)
    db.commit()
    db.refresh(client)
    return {
        "client_id": client.client_id,
        "client_name": client.client_name,
        "redirect_uris": payload.redirect_uris,
        "token_endpoint_auth_method": "none",
        "grant_types": ["authorization_code"],
        "response_types": ["code"],
    }


def _render_authorize_html(
    client_name: str,
    client_id: str,
    redirect_uri: str,
    state: str,
    code_challenge: str,
    code_challenge_method: str,
    resource: str,
    error: str = "",
) -> str:
    err_html = f'<div style="background:#FEE2E2;color:#DC2626;padding:10px 12px;border-radius:8px;font-size:13px;margin-bottom:16px;">{error}</div>' if error else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Authorize Claude — StorePilot</title>
  <style>
    body {{ font-family: Inter, -apple-system, sans-serif; background: #F7F7F2; color: #17251E; margin: 0; display: flex; align-items: center; justify-content: center; min-height: 100vh; padding: 16px; }}
    .card {{ background: #FFFFFF; border: 1px solid #E2E7E1; border-radius: 12px; max-width: 420px; width: 100%; padding: 28px; box-shadow: 0 2px 8px rgba(0,0,0,0.04); }}
    .brand {{ display: flex; align-items: center; gap: 10px; margin-bottom: 18px; }}
    .badge {{ width: 32px; height: 32px; border-radius: 8px; background: #287D57; color: #fff; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 13px; }}
    h1 {{ font-size: 18px; margin: 0 0 6px; }}
    p {{ font-size: 13px; color: #68736C; margin: 0 0 18px; line-height: 1.5; }}
    label {{ display: block; font-size: 13px; font-weight: 500; margin-bottom: 6px; }}
    input {{ width: 100%; padding: 10px 12px; border: 1px solid #E2E7E1; border-radius: 8px; font-size: 14px; margin-bottom: 14px; box-sizing: border-box; }}
    button {{ width: 100%; padding: 11px; background: #287D57; color: #fff; border: none; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; }}
    button:hover {{ background: #216848; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="brand">
      <div class="badge">SP</div>
      <strong>StorePilot</strong>
    </div>
    <h1>Authorize {client_name}</h1>
    <p>Sign in with your StorePilot merchant account to grant <strong>{client_name}</strong> access to manage your stores, products, and orders via MCP.</p>
    {err_html}
    <form method="POST" action="/oauth/authorize">
      <input type="hidden" name="client_id" value="{client_id}" />
      <input type="hidden" name="redirect_uri" value="{redirect_uri}" />
      <input type="hidden" name="state" value="{state}" />
      <input type="hidden" name="code_challenge" value="{code_challenge}" />
      <input type="hidden" name="code_challenge_method" value="{code_challenge_method}" />
      <input type="hidden" name="resource" value="{resource}" />
      <label>Merchant Email</label>
      <input type="email" name="email" required placeholder="you@business.com" />
      <label>Password</label>
      <input type="password" name="password" required placeholder="••••••••" />
      <button type="submit">Sign In &amp; Authorize</button>
    </form>
  </div>
</body>
</html>"""


@router.get("/oauth/authorize", response_class=HTMLResponse)
def authorize_get(
    client_id: str = Query(...),
    redirect_uri: str = Query(...),
    response_type: str = Query("code"),
    code_challenge: str = Query(...),
    code_challenge_method: str = Query("S256"),
    state: str = Query(""),
    resource: str = Query(""),
    db: Session = Depends(get_db),
):
    if response_type != "code":
        raise HTTPException(status_code=400, detail="Unsupported response_type")
    if code_challenge_method != "S256":
        raise HTTPException(status_code=400, detail="Only S256 PKCE code_challenge_method is supported")

    client = db.query(OAuthClient).filter(OAuthClient.client_id == client_id).first()
    if not client:
        raise HTTPException(status_code=400, detail="Unknown client_id")
    allowed_uris = json.loads(client.redirect_uris)
    if redirect_uri not in allowed_uris:
        raise HTTPException(status_code=400, detail="Invalid redirect_uri")

    return HTMLResponse(
        _render_authorize_html(
            client.client_name, client_id, redirect_uri, state, code_challenge, code_challenge_method, resource
        )
    )


@router.post("/oauth/authorize")
def authorize_post(
    client_id: str = Form(...),
    redirect_uri: str = Form(...),
    state: str = Form(""),
    code_challenge: str = Form(...),
    code_challenge_method: str = Form("S256"),
    resource: str = Form(""),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    client = db.query(OAuthClient).filter(OAuthClient.client_id == client_id).first()
    if not client:
        raise HTTPException(status_code=400, detail="Unknown client_id")
    allowed_uris = json.loads(client.redirect_uris)
    if redirect_uri not in allowed_uris:
        raise HTTPException(status_code=400, detail="Invalid redirect_uri")

    user = authenticate_user(db, email=email, password=password)
    if not user:
        return HTMLResponse(
            _render_authorize_html(
                client.client_name, client_id, redirect_uri, state, code_challenge, code_challenge_method, resource,
                error="Invalid email or password."
            ),
            status_code=401,
        )

    code = secrets.token_urlsafe(32)
    oauth_code = OAuthCode(
        code=code,
        client_id=client_id,
        user_id=user.id,
        redirect_uri=redirect_uri,
        code_challenge=code_challenge,
        code_challenge_method=code_challenge_method,
        resource=resource,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )
    db.add(oauth_code)
    db.commit()

    log_activity(db, user_id=user.id, action="MCP OAuth authorized", source="MCP",
                 entity_type="OAuthClient", entity_id=client_id, details=client.client_name)

    params = {"code": code}
    if state:
        params["state"] = state
    sep = "&" if "?" in redirect_uri else "?"
    return RedirectResponse(url=f"{redirect_uri}{sep}{urlencode(params)}", status_code=302)


@router.post("/oauth/token")
def oauth_token(
    grant_type: str = Form(...),
    code: str = Form(...),
    redirect_uri: str = Form(...),
    client_id: str = Form(...),
    code_verifier: str = Form(...),
    db: Session = Depends(get_db),
):
    if grant_type != "authorization_code":
        raise HTTPException(status_code=400, detail="Unsupported grant_type")

    record = db.query(OAuthCode).filter(OAuthCode.code == code).first()
    if not record or record.used or record.client_id != client_id or record.redirect_uri != redirect_uri:
        raise HTTPException(status_code=400, detail="Invalid authorization code")

    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Authorization code expired")

    # Verify PKCE S256
    digest = hashlib.sha256(code_verifier.encode("ascii")).digest()
    computed = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    if computed != record.code_challenge:
        raise HTTPException(status_code=400, detail="Invalid PKCE code_verifier")

    record.used = True
    db.commit()

    access_token = create_access_token(
        {"sub": record.user_id, "type": "mcp_oauth", "aud": record.resource or "mcp"},
        expires_delta=timedelta(hours=24),
    )
    return {
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in": 86400,
        "scope": "mcp:tools",
    }
