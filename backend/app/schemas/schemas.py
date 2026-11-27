"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator


# ── Auth ────────────────────────────────────────
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=1, max_length=255)
    business_name: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    business_name: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Store ───────────────────────────────────────
class StoreCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    logo_url: Optional[str] = None
    primary_color: Optional[str] = "#287D57"


class StoreUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    logo_url: Optional[str] = None
    primary_color: Optional[str] = None


class StoreResponse(BaseModel):
    id: str
    owner_id: str
    name: str
    slug: str
    description: Optional[str]
    logo_url: Optional[str]
    primary_color: str
    is_published: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Product ─────────────────────────────────────
class ProductCreate(BaseModel):
    store_id: str
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = None
    price: float = Field(gt=0)
    stock_quantity: int = Field(ge=0)
    image_url: Optional[str] = None
    sku: Optional[str] = None

    @field_validator("price")
    @classmethod
    def price_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Price must be positive")
        return round(v, 2)


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    image_url: Optional[str] = None
    sku: Optional[str] = None
    is_active: Optional[bool] = None

    @field_validator("price")
    @classmethod
    def price_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("Price must be positive")
        return round(v, 2) if v is not None else v


class ProductResponse(BaseModel):
    id: str
    store_id: str
    name: str
    description: Optional[str]
    category: Optional[str]
    price: float
    stock_quantity: int
    image_url: Optional[str]
    sku: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Inventory ───────────────────────────────────
class InventoryUpdate(BaseModel):
    stock_quantity: int = Field(ge=0)


# ── Orders ──────────────────────────────────────
class OrderItemCreate(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)


class CheckoutRequest(BaseModel):
    store_id: str
    customer_name: str = Field(min_length=1, max_length=255)
    customer_email: EmailStr
    customer_phone: Optional[str] = None
    delivery_address: str = Field(min_length=5)
    items: List[OrderItemCreate] = Field(min_length=1)
    idempotency_key: Optional[str] = None
    notes: Optional[str] = None


class OrderStatusUpdate(BaseModel):
    status: str


class OrderItemResponse(BaseModel):
    id: str
    product_id: str
    product_name: str
    quantity: int
    unit_price: float
    total_price: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: str
    store_id: str
    order_number: str
    customer_name: str
    customer_email: str
    status: str
    total_amount: float
    payment_method: str
    notes: Optional[str]
    items: List[OrderItemResponse]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OrderPublicResponse(BaseModel):
    """Minimal order info for customer lookup — no full address/phone."""
    order_number: str
    status: str
    total_amount: float
    payment_method: str
    items: List[OrderItemResponse]
    created_at: datetime

    model_config = {"from_attributes": True}


class OrderDetailResponse(OrderResponse):
    """Full order detail including customer phone and address (merchant only)."""
    customer_phone: Optional[str]
    delivery_address: str
    lookup_token: str

    model_config = {"from_attributes": True}


# ── Analytics ───────────────────────────────────
class SalesSummary(BaseModel):
    total_revenue: float
    pending_revenue: float
    total_orders: int
    active_products: int
    low_stock_products: int
    orders_by_status: dict
    daily_sales: List[dict]


# ── Activity Log ────────────────────────────────
class ActivityLogResponse(BaseModel):
    id: str
    action: str
    source: str
    entity_type: Optional[str]
    entity_id: Optional[str]
    details: Optional[str]
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
