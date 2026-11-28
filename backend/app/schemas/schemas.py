from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime


# ── Auth ──
class UserRegister(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ── Store ──
class StoreCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    logo_url: str = Field(default="", max_length=500)
    primary_color: str = Field(default="#287D57", max_length=7)


class StoreUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    logo_url: Optional[str] = Field(None, max_length=500)
    primary_color: Optional[str] = Field(None, max_length=7)


class StoreResponse(BaseModel):
    id: str
    user_id: str
    name: str
    description: str
    slug: str
    logo_url: str
    primary_color: str
    is_published: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Product ──
class ProductCreate(BaseModel):
    store_id: str
    name: str = Field(..., min_length=1, max_length=300)
    description: str = Field(default="", max_length=5000)
    category: str = Field(default="General", max_length=100)
    price: float = Field(..., gt=0)
    stock_quantity: int = Field(..., ge=0)
    image_url: str = Field(default="", max_length=500)
    sku: str = Field(default="", max_length=100)

    @field_validator("price")
    @classmethod
    def price_positive(cls, v):
        if v < 0:
            raise ValueError("Price cannot be negative")
        return round(v, 2)


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=300)
    description: Optional[str] = Field(None, max_length=5000)
    category: Optional[str] = Field(None, max_length=100)
    price: Optional[float] = Field(None, gt=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    image_url: Optional[str] = Field(None, max_length=500)
    sku: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None


class ProductResponse(BaseModel):
    id: str
    store_id: str
    name: str
    description: str
    category: str
    price: float
    stock_quantity: int
    image_url: str
    sku: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Order ──
class OrderItemCreate(BaseModel):
    product_id: str
    quantity: int = Field(..., gt=0)


class CheckoutRequest(BaseModel):
    store_id: str
    customer_name: str = Field(..., min_length=1, max_length=200)
    customer_email: EmailStr
    customer_phone: str = Field(default="", max_length=20)
    delivery_address: str = Field(..., min_length=5, max_length=1000)
    items: List[OrderItemCreate] = Field(..., min_length=1)
    idempotency_key: str = Field(..., min_length=1, max_length=100)


class OrderItemResponse(BaseModel):
    id: str
    product_id: Optional[str] = None
    product_name: str
    quantity: int
    unit_price: float
    total_price: float

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: str
    store_id: str
    order_number: str
    status: str
    total_amount: float
    payment_method: str
    customer_name: str
    customer_email: str
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []

    model_config = {"from_attributes": True}


class OrderPublicResponse(BaseModel):
    order_number: str
    status: str
    total_amount: float
    payment_method: str
    customer_name: str
    created_at: datetime
    items: List[OrderItemResponse] = []

    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def valid_status(cls, v):
        allowed = {"Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled"}
        if v not in allowed:
            raise ValueError(f"Status must be one of: {', '.join(sorted(allowed))}")
        return v


class OrderDetailResponse(OrderResponse):
    customer_phone: str = ""
    delivery_address: str = ""
    lookup_token: str = ""


# ── Analytics ──
class SalesSummary(BaseModel):
    total_revenue: float
    pending_revenue: float
    total_orders: int
    active_products: int
    low_stock_products: int
    orders_by_status: dict
    daily_sales: List[dict] = []


# ── Activity Log ──
class ActivityLogResponse(BaseModel):
    id: str
    action: str
    source: str
    entity_type: str
    entity_id: str
    details: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ── MCP Tokens ──
class McpTokenCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    expires_days: int = Field(default=30, ge=1, le=365)


class McpTokenResponse(BaseModel):
    id: str
    name: str
    token_prefix: str
    is_revoked: bool
    expires_at: datetime
    last_used_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class McpTokenCreatedResponse(McpTokenResponse):
    raw_token: str
