from app.db.database import SessionLocal
from app.models.models import User, Store, Product
from app.auth.auth import hash_password


DEMO_EMAIL = "demo@storepilot.app"
DEMO_SLUG = "urban-essentials"

DEMO_PRODUCTS = [
    {
        "name": "Black Cotton Crewneck T-Shirt",
        "description": "Heavyweight 240 GSM combed organic cotton tee with a relaxed everyday fit.",
        "category": "Apparel",
        "price": 499.0,
        "stock_quantity": 45,
        "sku": "UE-TSH-01",
        "image_url": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=800&q=80",
    },
    {
        "name": "Natural Canvas Tote Bag",
        "description": "Durable 12 oz unbleached cotton canvas tote with reinforced shoulder straps.",
        "category": "Accessories",
        "price": 649.0,
        "stock_quantity": 30,
        "sku": "UE-BAG-02",
        "image_url": "https://images.unsplash.com/photo-1544816155-12df9643f363?auto=format&fit=crop&w=800&q=80",
    },
    {
        "name": "Matte Ceramic Coffee Mug",
        "description": "Hand-glazed stoneware mug (350ml) designed for daily pour-over and espresso.",
        "category": "Home & Living",
        "price": 399.0,
        "stock_quantity": 25,
        "sku": "UE-MUG-03",
        "image_url": "https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?auto=format&fit=crop&w=800&q=80",
    },
    {
        "name": "Linen Button-Down Shirt",
        "description": "Breathable European flax linen shirt tailored for warm-weather comfort.",
        "category": "Apparel",
        "price": 1499.0,
        "stock_quantity": 18,
        "sku": "UE-SHT-04",
        "image_url": "https://images.unsplash.com/photo-1596755094514-f87e34085b2c?auto=format&fit=crop&w=800&q=80",
    },
    {
        "name": "Minimalist Leather Cardholder",
        "description": "Slim vegetable-tanned leather cardholder with four quick-access slots.",
        "category": "Accessories",
        "price": 899.0,
        "stock_quantity": 22,
        "sku": "UE-WLT-05",
        "image_url": "https://images.unsplash.com/photo-1627123424574-724758594e93?auto=format&fit=crop&w=800&q=80",
    },
    {
        "name": "Insulated Steel Water Bottle",
        "description": "Double-wall vacuum insulated 750ml bottle keeping drinks cold for 24 hours.",
        "category": "Lifestyle",
        "price": 799.0,
        "stock_quantity": 35,
        "sku": "UE-BTL-06",
        "image_url": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=800&q=80",
    },
]


def seed_demo_store() -> None:
    """Idempotently seed the Urban Essentials demo store separated from real merchant data."""
    db = SessionLocal()
    try:
        existing_store = db.query(Store).filter(Store.slug == DEMO_SLUG).first()
        if existing_store:
            return

        demo_user = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if not demo_user:
            demo_user = User(
                name="Urban Essentials Demo",
                email=DEMO_EMAIL,
                hashed_password=hash_password("DemoStoreOnly!2026"),
                is_active=True,
            )
            db.add(demo_user)
            db.flush()

        store = Store(
            user_id=demo_user.id,
            name="Urban Essentials",
            description="Curated minimal apparel, everyday accessories, and home essentials. (Demo Store)",
            slug=DEMO_SLUG,
            primary_color="#287D57",
            is_published=True,
        )
        db.add(store)
        db.flush()

        for item in DEMO_PRODUCTS:
            db.add(Product(store_id=store.id, **item))

        db.commit()
    finally:
        db.close()
