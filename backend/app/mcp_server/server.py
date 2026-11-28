from typing import Optional
from mcp.server.fastmcp import FastMCP, Context

from app.config import get_settings
from app.db.database import SessionLocal
from app.mcp_server.mcp_auth import get_authenticated_user
from app.services import services

settings = get_settings()

mcp = FastMCP(
    "StorePilot",
    instructions=(
        "StorePilot MCP Server. Manage your online stores, products, inventory, "
        "orders, and sales analytics through authenticated merchant tools."
    ),
    streamable_http_path="/",
    stateless_http=True,
)


def _serialize_store(store) -> dict:
    frontend_url = settings.FRONTEND_URL.rstrip("/")
    return {
        "id": store.id,
        "name": store.name,
        "description": store.description,
        "slug": store.slug,
        "logo_url": store.logo_url,
        "primary_color": store.primary_color,
        "is_published": store.is_published,
        "public_path": f"/store/{store.slug}",
        "public_url": f"{frontend_url}/store/{store.slug}",
        "created_at": store.created_at.isoformat() if store.created_at else None,
    }


def _serialize_product(p) -> dict:
    return {
        "id": p.id,
        "store_id": p.store_id,
        "name": p.name,
        "description": p.description,
        "category": p.category,
        "price": p.price,
        "stock_quantity": p.stock_quantity,
        "image_url": p.image_url,
        "sku": p.sku,
        "is_active": p.is_active,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    }


@mcp.tool()
def create_store(name: str, description: str = "", ctx: Context = None) -> dict:
    """Create a new online store for the authenticated merchant."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        store = services.create_store(db, user_id=user.id, name=name, description=description)
        services.log_activity(
            db, user_id=user.id, action="Store created", source="MCP",
            entity_type="Store", entity_id=store.id, details=store.name,
        )
        return {"success": True, "store": _serialize_store(store)}
    finally:
        db.close()


@mcp.tool()
def get_store_details(store_id: Optional[str] = None, ctx: Context = None) -> dict:
    """Return store details and publishing status for the authenticated merchant."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        if store_id:
            store = services.get_store_by_id(db, store_id=store_id, user_id=user.id)
            if not store:
                return {"success": False, "error": "Store not found or access denied"}
            stores_data = [_serialize_store(store)]
        else:
            stores = services.get_user_stores(db, user_id=user.id)
            stores_data = [_serialize_store(s) for s in stores]
        return {"success": True, "stores": stores_data}
    finally:
        db.close()


@mcp.tool()
def publish_store(store_id: str, ctx: Context = None) -> dict:
    """Publish a merchant-owned store and return its public storefront URL."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        store = services.publish_store(db, store_id=store_id, user_id=user.id, publish=True)
        if not store:
            return {"success": False, "error": "Store not found or access denied"}
        services.log_activity(
            db, user_id=user.id, action="Store published", source="MCP",
            entity_type="Store", entity_id=store.id, details=store.name,
        )
        data = _serialize_store(store)
        return {"success": True, "store": data, "public_url": data["public_url"]}
    finally:
        db.close()


@mcp.tool()
def add_product(
    store_id: str,
    name: str,
    description: str = "",
    category: str = "General",
    price: float = 0.0,
    stock_quantity: int = 0,
    image_url: str = "",
    sku: str = "",
    ctx: Context = None,
) -> dict:
    """Add a new product to a merchant-owned store."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        if price <= 0:
            return {"success": False, "error": "Price must be greater than 0"}
        product = services.create_product(
            db, user_id=user.id, store_id=store_id, name=name,
            description=description, category=category, price=price,
            stock_quantity=stock_quantity, image_url=image_url, sku=sku,
        )
        services.log_activity(
            db, user_id=user.id, action="Product created", source="MCP",
            entity_type="Product", entity_id=product.id, details=product.name,
        )
        return {"success": True, "product": _serialize_product(product)}
    except ValueError as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


@mcp.tool()
def update_product(
    product_id: str,
    name: Optional[str] = None,
    description: Optional[str] = None,
    category: Optional[str] = None,
    price: Optional[float] = None,
    stock_quantity: Optional[int] = None,
    image_url: Optional[str] = None,
    sku: Optional[str] = None,
    is_active: Optional[bool] = None,
    ctx: Context = None,
) -> dict:
    """Update an existing product owned by the authenticated merchant."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        updates = {
            k: v for k, v in {
                "name": name,
                "description": description,
                "category": category,
                "price": price,
                "stock_quantity": stock_quantity,
                "image_url": image_url,
                "sku": sku,
                "is_active": is_active,
            }.items() if v is not None
        }
        product = services.update_product(db, product_id=product_id, user_id=user.id, **updates)
        if not product:
            return {"success": False, "error": "Product not found or access denied"}
        services.log_activity(
            db, user_id=user.id, action="Product updated", source="MCP",
            entity_type="Product", entity_id=product.id, details=product.name,
        )
        return {"success": True, "product": _serialize_product(product)}
    except ValueError as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


@mcp.tool()
def list_products(
    store_id: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    ctx: Context = None,
) -> dict:
    """List products belonging to the authenticated merchant."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        products = services.get_products(
            db, user_id=user.id, store_id=store_id, category=category, search=search
        )
        return {"success": True, "count": len(products), "products": [_serialize_product(p) for p in products]}
    finally:
        db.close()


@mcp.tool()
def update_inventory(product_id: str, stock_quantity: int, ctx: Context = None) -> dict:
    """Update the available stock quantity for a merchant-owned product."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        product = services.update_inventory(db, product_id=product_id, user_id=user.id, stock_quantity=stock_quantity)
        if not product:
            return {"success": False, "error": "Product not found or access denied"}
        services.log_activity(
            db, user_id=user.id, action="Inventory updated", source="MCP",
            entity_type="Product", entity_id=product.id,
            details=f"{product.name}: stock set to {stock_quantity}",
        )
        return {"success": True, "product": _serialize_product(product)}
    except ValueError as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


@mcp.tool()
def get_orders(
    store_id: Optional[str] = None,
    status: Optional[str] = None,
    search: Optional[str] = None,
    ctx: Context = None,
) -> dict:
    """Retrieve orders for the authenticated merchant with minimal customer PII exposure."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        orders = services.get_orders(
            db, user_id=user.id, store_id=store_id, status_filter=status, search=search
        )
        result = []
        for o in orders:
            result.append({
                "id": o.id,
                "store_id": o.store_id,
                "order_number": o.order_number,
                "status": o.status,
                "total_amount": o.total_amount,
                "payment_method": o.payment_method,
                "customer_name": o.customer_name,
                "created_at": o.created_at.isoformat() if o.created_at else None,
                "items": [
                    {
                        "product_id": item.product_id,
                        "product_name": item.product_name,
                        "quantity": item.quantity,
                        "unit_price": item.unit_price,
                        "total_price": item.total_price,
                    }
                    for item in o.items
                ],
            })
        return {"success": True, "count": len(result), "orders": result}
    finally:
        db.close()


@mcp.tool()
def update_order_status(order_id: str, status: str, ctx: Context = None) -> dict:
    """Update an order status using valid transitions (Pending -> Confirmed -> Processing -> Shipped -> Delivered, or Cancelled)."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        order = services.update_order_status(db, order_id=order_id, user_id=user.id, new_status=status)
        if not order:
            return {"success": False, "error": "Order not found or access denied"}
        services.log_activity(
            db, user_id=user.id, action="Order status updated", source="MCP",
            entity_type="Order", entity_id=order.id, details=f"{order.order_number} -> {status}",
        )
        return {
            "success": True,
            "order": {
                "id": order.id,
                "order_number": order.order_number,
                "status": order.status,
                "total_amount": order.total_amount,
            },
        }
    except ValueError as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


@mcp.tool()
def get_sales_summary(store_id: Optional[str] = None, ctx: Context = None) -> dict:
    """Return real database-derived sales and revenue statistics for the authenticated merchant."""
    db = SessionLocal()
    try:
        user = get_authenticated_user(ctx, db)
        summary = services.get_sales_summary(db, user_id=user.id, store_id=store_id)
        services.log_activity(
            db, user_id=user.id, action="Sales summary queried", source="MCP",
            entity_type="Analytics", entity_id=store_id or "all",
        )
        return {"success": True, "summary": summary}
    finally:
        db.close()
