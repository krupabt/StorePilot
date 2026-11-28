# Connecting Claude to StorePilot via MCP

StorePilot exposes a remote **Streamable HTTP** MCP server at:
- Local: `http://localhost:8000/mcp/`
- Production: `https://<your-render-backend>.onrender.com/mcp/`

## Authentication
1. Sign in to your StorePilot merchant dashboard.
2. Navigate to **Connect Claude** in the sidebar.
3. Copy your **MCP Server URL** and **Merchant Bearer Token**.
4. Configure your MCP client to send the header:
   `Authorization: Bearer <your-jwt-token>`

## Available MCP Tools
- `create_store(name, description)`
- `get_store_details(store_id?)`
- `publish_store(store_id)`
- `add_product(store_id, name, description, category, price, stock_quantity, image_url?, sku?)`
- `update_product(product_id, ...)`
- `list_products(store_id?, category?, search?)`
- `update_inventory(product_id, stock_quantity)`
- `get_orders(store_id?, status?, search?)`
- `update_order_status(order_id, status)`
- `get_sales_summary(store_id?)`
