# StorePilot — MCP Setup Guide

## Endpoint
- **Local**: `http://localhost:8000/mcp/`
- **Production**: `https://<your-render-backend>.onrender.com/mcp/`

## Option 1: Claude.ai Custom Connector (OAuth 2.1 + PKCE)
1. Open Claude Custom Connectors settings and add the MCP Server URL (`https://<your-render-backend>.onrender.com/mcp/`).
2. Claude receives `401 Unauthorized` with `WWW-Authenticate: Bearer ... resource_metadata="..."` and discovers `/.well-known/oauth-protected-resource` and `/.well-known/oauth-authorization-server`.
3. Claude registers via `/oauth/register` and opens `/oauth/authorize` in your browser.
4. Sign in with your StorePilot merchant email and password to grant access.

## Option 2: Revocable MCP Bearer Token (Claude Desktop / MCP Inspector)
1. Sign in to the StorePilot Merchant Dashboard → **Connect Claude**.
2. Generate a named, expiring token (`sp_mcp_...`).
3. Pass `Authorization: Bearer sp_mcp_...` in your MCP client headers. You can revoke any token immediately from the dashboard.

## Registered MCP Tools (10)
`create_store`, `get_store_details`, `publish_store`, `add_product`, `update_product`, `list_products`, `update_inventory`, `get_orders`, `update_order_status`, `get_sales_summary`.
