import re
import uuid
import secrets
from datetime import datetime, timezone, timedelta
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from app.models.models import User, Store, Product, Order, OrderItem, ActivityLog
from app.auth.auth import hash_password, verify_password


def _generate_slug(name: str, db: Session) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not base:
        base = "store"
    slug = base
    counter = 1
    while db.query(Store).filter(Store.slug == slug).first():
        slug = f"{base}-{counter}"
        counter += 1
    return slug


def _generate_order_number() -> str:
    ts = datetime.now(timezone.utc).strftime("%y%m%d")
    rand = secrets.token_hex(3).upper()
    return f"SP-{ts}-{rand}"


# ── Status transitions ──
VALID_TRANSITIONS = {
    "Pending": ["Confirmed", "Cancelled"],
    "Confirmed": ["Processing", "Cancelled"],
    "Processing": ["Shipped", "Cancelled"],
    "Shipped": ["Delivered"],
    "Delivered": [],
    "Cancelled": [],
}


def log_activity(
    db: Session,
    user_id: str,
    action: str,
    source: str = "Dashboard",
    entity_type: str = "",
    entity_id: str = "",
    details: str = "",
    status: str = "success",
):
    log = ActivityLog(
        user_id=user_id,
        action=action,
        source=source,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
        status=status,
    )
    db.add(log)
    db.commit()
    return log


# ── User services ──
def register_user(db: Session, name: str, email: str, password: str) -> User:
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise ValueError("Email already registered")
    user = User(
        name=name,
        email=email,
        hashed_password=hash_password(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


# ── Store services ──
def create_store(db: Session, user_id: str, name: str, description: str = "",
                 logo_url: str = "", primary_color: str = "#287D57") -> Store:
    slug = _generate_slug(name, db)
    store = Store(
        user_id=user_id,
        name=name,
        description=description,
        slug=slug,
        logo_url=logo_url,
        primary_color=primary_color,
    )
    db.add(store)
    db.commit()
    db.refresh(store)
    return store


def get_user_stores(db: Session, user_id: str) -> List[Store]:
    return db.query(Store).filter(Store.user_id == user_id).order_by(Store.created_at.desc()).all()


def get_store_by_id(db: Session, store_id: str, user_id: str) -> Optional[Store]:
    return db.query(Store).filter(Store.id == store_id, Store.user_id == user_id).first()


def get_store_by_slug(db: Session, slug: str) -> Optional[Store]:
    return db.query(Store).filter(Store.slug == slug, Store.is_published == True).first()


def update_store(db: Session, store_id: str, user_id: str, **kwargs) -> Optional[Store]:
    store = get_store_by_id(db, store_id, user_id)
    if not store:
        return None
    for k, v in kwargs.items():
        if v is not None and hasattr(store, k):
            setattr(store, k, v)
    store.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(store)
    return store


def publish_store(db: Session, store_id: str, user_id: str, publish: bool = True) -> Optional[Store]:
    store = get_store_by_id(db, store_id, user_id)
    if not store:
        return None
    store.is_published = publish
    store.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(store)
    return store


# ── Product services ──
def create_product(db: Session, user_id: str, store_id: str, name: str,
                   description: str = "", category: str = "General",
                   price: float = 0, stock_quantity: int = 0,
                   image_url: str = "", sku: str = "") -> Product:
    store = get_store_by_id(db, store_id, user_id)
    if not store:
        raise ValueError("Store not found or access denied")
    if price < 0:
        raise ValueError("Price cannot be negative")
    if stock_quantity < 0:
        raise ValueError("Stock cannot be negative")
    product = Product(
        store_id=store_id,
        name=name,
        description=description,
        category=category,
        price=round(price, 2),
        stock_quantity=stock_quantity,
        image_url=image_url,
        sku=sku,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_products(db: Session, user_id: str, store_id: Optional[str] = None,
                 category: Optional[str] = None, search: Optional[str] = None,
                 sort_by: str = "created_at", sort_dir: str = "desc") -> List[Product]:
    q = db.query(Product).join(Store).filter(Store.user_id == user_id)
    if store_id:
        q = q.filter(Product.store_id == store_id)
    if category:
        q = q.filter(Product.category == category)
    if search:
        q = q.filter(Product.name.ilike(f"%{search}%"))
    col = getattr(Product, sort_by, Product.created_at)
    q = q.order_by(col.desc() if sort_dir == "desc" else col.asc())
    return q.all()


def get_product_by_id(db: Session, product_id: str, user_id: str) -> Optional[Product]:
    return (
        db.query(Product)
        .join(Store)
        .filter(Product.id == product_id, Store.user_id == user_id)
        .first()
    )


def update_product(db: Session, product_id: str, user_id: str, **kwargs) -> Optional[Product]:
    product = get_product_by_id(db, product_id, user_id)
    if not product:
        return None
    if "price" in kwargs and kwargs["price"] is not None and kwargs["price"] < 0:
        raise ValueError("Price cannot be negative")
    if "stock_quantity" in kwargs and kwargs["stock_quantity"] is not None and kwargs["stock_quantity"] < 0:
        raise ValueError("Stock cannot be negative")
    for k, v in kwargs.items():
        if v is not None and hasattr(product, k):
            setattr(product, k, v)
    product.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: str, user_id: str) -> bool:
    product = get_product_by_id(db, product_id, user_id)
    if not product:
        return False
    db.delete(product)
    db.commit()
    return True


def update_inventory(db: Session, product_id: str, user_id: str, stock_quantity: int) -> Optional[Product]:
    if stock_quantity < 0:
        raise ValueError("Stock cannot be negative")
    return update_product(db, product_id, user_id, stock_quantity=stock_quantity)


# ── Storefront services (public, no user_id needed) ──
def get_public_store(db: Session, slug: str) -> Optional[Store]:
    return db.query(Store).filter(Store.slug == slug, Store.is_published == True).first()


def get_public_products(db: Session, store_id: str, category: Optional[str] = None,
                        search: Optional[str] = None) -> List[Product]:
    q = db.query(Product).filter(
        Product.store_id == store_id,
        Product.is_active == True,
        Product.stock_quantity > 0,
    )
    if category:
        q = q.filter(Product.category == category)
    if search:
        q = q.filter(Product.name.ilike(f"%{search}%"))
    return q.order_by(Product.created_at.desc()).all()


def get_public_product(db: Session, store_id: str, product_id: str) -> Optional[Product]:
    return db.query(Product).filter(
        Product.id == product_id,
        Product.store_id == store_id,
        Product.is_active == True,
    ).first()


# ── Order services ──
def checkout(db: Session, store_id: str, customer_name: str, customer_email: str,
             customer_phone: str, delivery_address: str,
             items: list, idempotency_key: str) -> Order:
    # Check idempotency - prevent duplicate submissions
    existing = db.query(Order).filter(Order.lookup_token == idempotency_key).first()
    if existing:
        return existing

    store = db.query(Store).filter(Store.id == store_id, Store.is_published == True).first()
    if not store:
        raise ValueError("Store not found or not published")

    total = 0.0
    order_items_data = []
    for item in items:
        product = db.query(Product).filter(
            Product.id == item["product_id"],
            Product.store_id == store_id,
            Product.is_active == True,
        ).with_for_update().first()
        if not product:
            raise ValueError(f"Product {item['product_id']} not found or unavailable")
        if product.stock_quantity < item["quantity"]:
            raise ValueError(f"Insufficient stock for {product.name}. Available: {product.stock_quantity}")

        line_total = round(product.price * item["quantity"], 2)
        order_items_data.append({
            "product": product,
            "quantity": item["quantity"],
            "unit_price": product.price,
            "total_price": line_total,
        })
        total += line_total

    # Create order
    order = Order(
        store_id=store_id,
        order_number=_generate_order_number(),
        lookup_token=idempotency_key,
        customer_name=customer_name,
        customer_email=customer_email,
        customer_phone=customer_phone,
        delivery_address=delivery_address,
        total_amount=round(total, 2),
    )
    db.add(order)
    db.flush()

    for oi in order_items_data:
        order_item = OrderItem(
            order_id=order.id,
            product_id=oi["product"].id,
            product_name=oi["product"].name,
            quantity=oi["quantity"],
            unit_price=oi["unit_price"],
            total_price=oi["total_price"],
        )
        db.add(order_item)
        oi["product"].stock_quantity -= oi["quantity"]

    db.commit()
    db.refresh(order)
    return order


def get_orders(db: Session, user_id: str, store_id: Optional[str] = None,
               status_filter: Optional[str] = None,
               search: Optional[str] = None) -> List[Order]:
    q = db.query(Order).join(Store).filter(Store.user_id == user_id)
    if store_id:
        q = q.filter(Order.store_id == store_id)
    if status_filter:
        q = q.filter(Order.status == status_filter)
    if search:
        q = q.filter(Order.order_number.ilike(f"%{search}%"))
    return q.order_by(Order.created_at.desc()).all()


def get_order_by_id(db: Session, order_id: str, user_id: str) -> Optional[Order]:
    return (
        db.query(Order)
        .join(Store)
        .filter(Order.id == order_id, Store.user_id == user_id)
        .first()
    )


def get_order_by_token(db: Session, lookup_token: str) -> Optional[Order]:
    return db.query(Order).filter(Order.lookup_token == lookup_token).first()


def update_order_status(db: Session, order_id: str, user_id: str, new_status: str) -> Optional[Order]:
    order = get_order_by_id(db, order_id, user_id)
    if not order:
        return None
    allowed = VALID_TRANSITIONS.get(order.status, [])
    if new_status not in allowed:
        raise ValueError(
            f"Cannot transition from '{order.status}' to '{new_status}'. "
            f"Allowed: {', '.join(allowed) if allowed else 'none'}"
        )
    if new_status == "Cancelled" and order.status not in ("Delivered", "Cancelled"):
        for item in order.items:
            product = db.query(Product).filter(Product.id == item.product_id).first()
            if product:
                product.stock_quantity += item.quantity
    order.status = new_status
    order.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(order)
    return order


# ── Analytics ──
def get_sales_summary(db: Session, user_id: str, store_id: Optional[str] = None) -> dict:
    base = db.query(Order).join(Store).filter(Store.user_id == user_id)
    if store_id:
        base = base.filter(Order.store_id == store_id)

    delivered = base.filter(Order.status == "Delivered").all()
    total_revenue = sum(o.total_amount for o in delivered)

    pending_statuses = ["Pending", "Confirmed", "Processing", "Shipped"]
    pending_orders = base.filter(Order.status.in_(pending_statuses)).all()
    pending_revenue = sum(o.total_amount for o in pending_orders)

    all_orders = base.all()
    orders_by_status = {}
    for o in all_orders:
        orders_by_status[o.status] = orders_by_status.get(o.status, 0) + 1

    # Product stats
    prod_q = db.query(Product).join(Store).filter(Store.user_id == user_id)
    if store_id:
        prod_q = prod_q.filter(Product.store_id == store_id)
    all_products = prod_q.all()
    active_products = sum(1 for p in all_products if p.is_active)
    low_stock = sum(1 for p in all_products if p.is_active and p.stock_quantity <= 5)

    # Daily sales (last 30 days)
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    recent = base.filter(Order.created_at >= thirty_days_ago).all()
    daily = {}
    for o in recent:
        day = o.created_at.strftime("%Y-%m-%d")
        if day not in daily:
            daily[day] = {"date": day, "orders": 0, "revenue": 0}
        daily[day]["orders"] += 1
        if o.status == "Delivered":
            daily[day]["revenue"] += o.total_amount

    daily_sales = sorted(daily.values(), key=lambda x: x["date"])

    return {
        "total_revenue": round(total_revenue, 2),
        "pending_revenue": round(pending_revenue, 2),
        "total_orders": len(all_orders),
        "active_products": active_products,
        "low_stock_products": low_stock,
        "orders_by_status": orders_by_status,
        "daily_sales": daily_sales,
    }


# ── Activity logs ──
def get_activity_logs(db: Session, user_id: str, limit: int = 50) -> List[ActivityLog]:
    return (
        db.query(ActivityLog)
        .filter(ActivityLog.user_id == user_id)
        .order_by(ActivityLog.created_at.desc())
        .limit(limit)
        .all()
    )
