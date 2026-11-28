# StorePilot — 5-Minute Video Presentation & Demo Script

## Minute 0:00 – 0:45 | Introduction & Problem
- **Screen**: Landing Page (`/`).
- **Narration**: "Hi, I'm presenting StorePilot — a SaaS commerce platform where small business owners build and run their online store through Claude using the Model Context Protocol. Unlike AI-wrapper apps, StorePilot has zero embedded AI APIs and zero AI inference costs. Claude connects externally via MCP, while StorePilot handles persistent PostgreSQL storage, business rules, and an independent storefront."

## Minute 0:45 – 1:45 | Demo Storefront & Independent Checkout
- **Action**: Click **Explore Demo Store** (`/store/urban-essentials`).
- **Narration**: "Here is our Urban Essentials demo store with 6 products. Notice customers don't need Claude or any AI account. Let's search for a product, add the Black Cotton Crewneck T-Shirt to the cart, proceed to Cash on Delivery checkout, and place an order."
- **Action**: Complete checkout and show the **Order Confirmed** tracking page (`/store/urban-essentials/order/<token>`).

## Minute 1:45 – 2:45 | Merchant Registration & Connect Claude
- **Action**: Register a new merchant at `/register`, show the empty Dashboard Overview, then open **Connect Claude** (`/dashboard/connect`).
- **Narration**: "In the Connect Claude page, merchants get their remote Streamable HTTP MCP endpoint. StorePilot supports both OAuth 2.1 + PKCE for Claude Custom Connectors and revocable, expiring `sp_mcp_` Bearer tokens for Claude Desktop and MCP Inspector."
- **Action**: Generate a revocable MCP token.

## Minute 2:45 – 4:15 | Live Claude MCP Execution → Storefront → Order Retrieval
- **Action**: Show Claude (or MCP Inspector) connected to `/mcp/`:
  1. `"Create a store called Artisan Studio with handmade ceramics."` → `create_store` executes.
  2. `"Add a Ceramic Pour-Over Dripper priced at ₹899 with 20 units."` → `add_product` executes.
  3. `"Publish my store and give me its public URL."` → `publish_store` executes.
- **Action**: Open the returned `/store/artisan-studio` URL in the browser, place a customer COD order, then in Claude ask: `"Show my recent orders and sales summary."` → `get_orders` and `get_sales_summary` return the real order from PostgreSQL.

## Minute 4:15 – 5:00 | Dashboard Audit Log & Wrap-Up
- **Action**: Return to Merchant Dashboard → **Overview**, **Orders**, and **Activity Log**.
- **Narration**: "Everything is reflected in real time in the merchant dashboard, and the Activity Log distinguishes Dashboard actions from MCP actions. Even if Claude is closed, the storefront keeps running 24/7. Thank you!"
