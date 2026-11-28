# StorePilot — System Architecture

## Technology Stack
- **Frontend**: React 18, Vite, Tailwind CSS, Recharts, Lucide React (deployed on Vercel)
- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2.0 (deployed on Render)
- **Database**: Supabase PostgreSQL (SQLite for isolated local tests)
- **MCP Server**: Official Python `mcp` SDK (`FastMCP`, `stateless_http=True`, Streamable HTTP at `/mcp/`)
- **Authentication**:
  - Merchant Dashboard: JWT Bearer tokens (`bcrypt` password hashing)
  - Claude Custom Connectors: OAuth 2.1 + PKCE (`S256`), RFC 9728 Protected Resource Metadata, RFC 8414 Authorization Server Metadata, RFC 7591 Dynamic Client Registration
  - Developer / Claude Desktop: Revocable, expiring `sp_mcp_...` Bearer tokens (SHA-256 hashed in DB)

## Data Flow
```text
Claude Client ──(OAuth 2.1 / Bearer Token, Streamable HTTP /mcp/)──▶ FastAPI + FastMCP
                                                                            │
Merchant Browser ──(JWT, REST /api/*)───────────────────────────────────────┤
                                                                            ▼
Customer Browser ──(Public /api/storefront/*)──────────────────────▶ Service Layer ──▶ PostgreSQL
```

## Database Schema
- `users`: Merchant accounts
- `stores`: Store profiles, unique slugs, branding, publishing status
- `products`: Catalog items, prices, stock quantities, SKUs
- `orders` & `order_items`: Atomic COD checkout, idempotency `lookup_token`, validated status transitions
- `activity_logs`: Audit trail tagged with `source` (`Dashboard` or `MCP`)
- `mcp_tokens`, `oauth_clients`, `oauth_codes`: Secure MCP & OAuth 2.1 credentials
