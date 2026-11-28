# StorePilot — Test Report

## Backend & MCP Integration Suite (`pytest`)
Command:
```powershell
cd d:\StorePilot\backend
python -m pytest -v tests/test_storepilot.py
```

Result: **7 passed, 0 failed** (31.86s)

| Test Case | Scope Verified | Status |
| --- | --- | --- |
| `test_health` | `GET /api/health` returns healthy status | PASSED |
| `test_auth_register_login_me` | Merchant registration, duplicate rejection, OAuth2 login, `/api/auth/me`, 401 unauthenticated | PASSED |
| `test_store_product_order_full_flow` | Store CRUD/publish, tenant isolation, product validation/CRUD/delete, insufficient stock, COD checkout, idempotency, atomic stock reduction, status transitions, analytics | PASSED |
| `test_mcp_streamable_http_end_to_end` | Official MCP `streamablehttp_client` init, 10-tool discovery, `create_store`, `add_product`, `publish_store`, public checkout, `get_orders` via MCP, cross-merchant rejection, MCP activity log | PASSED |
| `test_oauth_metadata_and_pkce_flow` | RFC 9728 PRM, RFC 8414 AS metadata, RFC 7591 `/oauth/register`, `/oauth/authorize`, `/oauth/token` with PKCE `S256` | PASSED |
| `test_mcp_token_lifecycle_and_revocation` | Revocable `sp_mcp_...` token creation, listing, and revocation | PASSED |
| `test_mcp_401_and_demo_store_seed` | `Urban Essentials` demo store with 6 products + unauthenticated `/mcp/` returning 401 `WWW-Authenticate` | PASSED |

## Frontend Production Build (`vite build`)
Command:
```powershell
cd d:\StorePilot\frontend
npm run build
```
Result: **Succeeded** (`2071 modules transformed`, 0 errors).

## Zero Embedded AI Verification
Scanned `backend/app` and `frontend/src` for OpenAI, Anthropic, Gemini, LangChain, and AI API keys: **0 matches found**.
