import os
import sys
import time
import uuid
import socket
import asyncio
import subprocess
import pytest
import httpx
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from app.db.database import Base, get_db
from app.main import app


TEST_DB_PATH = "./test_storepilot.db"
TEST_DATABASE_URL = f"sqlite:///{TEST_DB_PATH}"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


@pytest.fixture
def client():
    return TestClient(app)


def register_and_login(client: TestClient, email: str, name: str = "Merchant", password: str = "secret123"):
    r = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    assert r.status_code == 201
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}, token


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_auth_register_login_me(client):
    email = f"auth_{uuid.uuid4().hex[:6]}@test.com"
    headers, _ = register_and_login(client, email, "Alice")

    # Duplicate email fails
    dup = client.post("/api/auth/register", json={"name": "Alice", "email": email, "password": "secret123"})
    assert dup.status_code == 400

    # Login
    login = client.post("/api/auth/login", data={"username": email, "password": "secret123"})
    assert login.status_code == 200
    assert "access_token" in login.json()

    # Me
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == email

    # Unauthenticated fails
    assert client.get("/api/auth/me").status_code == 401


def test_store_product_order_full_flow(client):
    h1, _ = register_and_login(client, f"m1_{uuid.uuid4().hex[:6]}@test.com", "Merchant One")
    h2, _ = register_and_login(client, f"m2_{uuid.uuid4().hex[:6]}@test.com", "Merchant Two")

    # Create store
    s_res = client.post("/api/stores", json={"name": "Green Market", "description": "Fresh goods"}, headers=h1)
    assert s_res.status_code == 201
    store = s_res.json()
    store_id = store["id"]
    slug = store["slug"]

    # Unpublished store not public
    assert client.get(f"/api/storefront/{slug}").status_code == 404

    # Publish store
    pub = client.post(f"/api/stores/{store_id}/publish", headers=h1)
    assert pub.status_code == 200
    assert pub.json()["is_published"] is True

    # Public storefront available
    assert client.get(f"/api/storefront/{slug}").status_code == 200

    # Cross-merchant access rejected
    assert client.get(f"/api/stores/{store_id}", headers=h2).status_code == 404

    # Negative price / stock rejected
    bad_prod = client.post("/api/products", json={
        "store_id": store_id, "name": "Bad", "price": -10, "stock_quantity": 5
    }, headers=h1)
    assert bad_prod.status_code == 422

    # Create product
    p_res = client.post("/api/products", json={
        "store_id": store_id,
        "name": "Organic Tea",
        "description": "Assam leaf",
        "category": "Beverages",
        "price": 250.0,
        "stock_quantity": 10,
        "sku": "TEA-01",
    }, headers=h1)
    assert p_res.status_code == 201
    prod_id = p_res.json()["id"]

    # Update product & inventory
    upd = client.put(f"/api/products/{prod_id}", json={"price": 300.0}, headers=h1)
    assert upd.status_code == 200
    assert upd.json()["price"] == 300.0

    inv = client.put(f"/api/products/{prod_id}/inventory", json={"stock_quantity": 8}, headers=h1)
    assert inv.status_code == 200
    assert inv.json()["stock_quantity"] == 8

    # Insufficient stock checkout
    insuff = client.post("/api/storefront/checkout", json={
        "store_id": store_id,
        "customer_name": "Bob",
        "customer_email": "bob@test.com",
        "customer_phone": "9999999999",
        "delivery_address": "123 Main Street",
        "items": [{"product_id": prod_id, "quantity": 20}],
        "idempotency_key": f"key-{uuid.uuid4().hex}",
    })
    assert insuff.status_code == 400

    # Valid checkout + duplicate prevention
    idem_key = f"key-{uuid.uuid4().hex}"
    checkout_payload = {
        "store_id": store_id,
        "customer_name": "Bob",
        "customer_email": "bob@test.com",
        "customer_phone": "9999999999",
        "delivery_address": "123 Main Street",
        "items": [{"product_id": prod_id, "quantity": 3}],
        "idempotency_key": idem_key,
    }
    c1 = client.post("/api/storefront/checkout", json=checkout_payload)
    assert c1.status_code == 201
    order = c1.json()
    assert order["total_amount"] == 900.0
    assert order["status"] == "Pending"

    # Duplicate checkout returns same order without reducing stock again
    c2 = client.post("/api/storefront/checkout", json=checkout_payload)
    assert c2.status_code == 201
    assert c2.json()["id"] == order["id"]

    # Stock reduced from 8 -> 5
    p_after = client.get(f"/api/products/{prod_id}", headers=h1).json()
    assert p_after["stock_quantity"] == 5

    # Public order tracking
    track = client.get(f"/api/storefront/orders/{idem_key}")
    assert track.status_code == 200
    assert track.json()["order_number"] == order["order_number"]

    # Invalid order status transition
    bad_status = client.put(f"/api/orders/{order['id']}/status", json={"status": "Delivered"}, headers=h1)
    assert bad_status.status_code == 400

    # Valid transitions: Pending -> Confirmed -> Processing -> Shipped -> Delivered
    for st in ["Confirmed", "Processing", "Shipped", "Delivered"]:
        r_st = client.put(f"/api/orders/{order['id']}/status", json={"status": st}, headers=h1)
        assert r_st.status_code == 200
        assert r_st.json()["status"] == st

    # Analytics reflects delivered revenue
    analytics = client.get("/api/analytics/summary", headers=h1).json()
    assert analytics["total_revenue"] == 900.0
    assert analytics["total_orders"] == 1
    assert analytics["low_stock_products"] == 1  # stock is 5

    # Delete product
    del_res = client.delete(f"/api/products/{prod_id}", headers=h1)
    assert del_res.status_code == 204
    assert client.get(f"/api/products/{prod_id}", headers=h1).status_code == 404


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_mcp_streamable_http_end_to_end():
    """Verify real MCP SDK initialization, tool discovery, auth, and end-to-end store->checkout->MCP order retrieval."""
    port = _free_port()
    env = os.environ.copy()
    env["DATABASE_URL"] = "sqlite:///./test_mcp_e2e.db"
    if os.path.exists("./test_mcp_e2e.db"):
        os.remove("./test_mcp_e2e.db")

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base_url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(40):
            try:
                if httpx.get(f"{base_url}/api/health", timeout=1.0).status_code == 200:
                    break
            except Exception:
                time.sleep(0.25)

        r1 = httpx.post(f"{base_url}/api/auth/register", json={
            "name": "MCP Merchant", "email": "mcp_m1@test.com", "password": "password123"
        })
        assert r1.status_code == 201
        token1 = r1.json()["access_token"]

        r2 = httpx.post(f"{base_url}/api/auth/register", json={
            "name": "Other Merchant", "email": "mcp_m2@test.com", "password": "password123"
        })
        assert r2.status_code == 201
        token2 = r2.json()["access_token"]

        async def run_mcp():
            import json
            headers1 = {"Authorization": f"Bearer {token1}"}
            async with streamablehttp_client(f"{base_url}/mcp/", headers=headers1) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    names = {t.name for t in tools.tools}
                    expected = {
                        "create_store", "get_store_details", "publish_store",
                        "add_product", "update_product", "list_products",
                        "update_inventory", "get_orders", "update_order_status", "get_sales_summary",
                    }
                    assert expected.issubset(names)

                    # 1. Create store via MCP
                    s_res = await session.call_tool("create_store", {
                        "name": "Urban Essentials", "description": "Minimal clothing"
                    })
                    store_data = json.loads(s_res.content[0].text)
                    assert store_data["success"] is True
                    store_id = store_data["store"]["id"]
                    slug = store_data["store"]["slug"]

                    # 2. Add product via MCP
                    p_res = await session.call_tool("add_product", {
                        "store_id": store_id,
                        "name": "Black Cotton T-Shirt",
                        "description": "100% organic cotton",
                        "category": "Apparel",
                        "price": 499.0,
                        "stock_quantity": 50,
                    })
                    prod_data = json.loads(p_res.content[0].text)
                    assert prod_data["success"] is True
                    prod_id = prod_data["product"]["id"]

                    # 3. Publish store via MCP
                    pub_res = await session.call_tool("publish_store", {"store_id": store_id})
                    pub_data = json.loads(pub_res.content[0].text)
                    assert pub_data["success"] is True
                    assert f"/store/{slug}" in pub_data["public_url"]

                    # 4. Customer places order on public storefront (no Claude / no auth)
                    cust_order = httpx.post(f"{base_url}/api/storefront/checkout", json={
                        "store_id": store_id,
                        "customer_name": "Customer One",
                        "customer_email": "cust@test.com",
                        "customer_phone": "9876543210",
                        "delivery_address": "42 MG Road, Bengaluru",
                        "items": [{"product_id": prod_id, "quantity": 2}],
                        "idempotency_key": "mcp-e2e-order-1",
                    })
                    assert cust_order.status_code == 201

                    # 5. Claude retrieves the order via MCP
                    ord_res = await session.call_tool("get_orders", {"store_id": store_id})
                    ord_data = json.loads(ord_res.content[0].text)
                    assert ord_data["success"] is True
                    assert ord_data["count"] == 1
                    assert ord_data["orders"][0]["total_amount"] == 998.0

            # 6. Cross-merchant MCP access rejected
            headers2 = {"Authorization": f"Bearer {token2}"}
            async with streamablehttp_client(f"{base_url}/mcp/", headers=headers2) as (r2_in, w2_out, _):
                async with ClientSession(r2_in, w2_out) as s2:
                    await s2.initialize()
                    cross = await s2.call_tool("get_store_details", {"store_id": store_id})
                    cross_data = json.loads(cross.content[0].text)
                    assert cross_data["success"] is False

        asyncio.run(run_mcp())

        # Verify activity log recorded MCP actions
        logs = httpx.get(f"{base_url}/api/activity-logs", headers={"Authorization": f"Bearer {token1}"}).json()
        assert any(l["source"] == "MCP" and l["action"] == "Store created" for l in logs)
        assert any(l["source"] == "MCP" and l["action"] == "Product created" for l in logs)
    finally:
        proc.kill()
        proc.wait(timeout=5)
        if os.path.exists("./test_mcp_e2e.db"):
            os.remove("./test_mcp_e2e.db")


def test_oauth_metadata_and_pkce_flow(client):
    import base64
    import hashlib

    email = f"oauth_{uuid.uuid4().hex[:6]}@test.com"
    register_and_login(client, email, "OAuth Merchant", "password123")

    # 1. Discovery endpoints
    prm = client.get("/.well-known/oauth-protected-resource")
    assert prm.status_code == 200
    assert "authorization_servers" in prm.json()

    asm = client.get("/.well-known/oauth-authorization-server")
    assert asm.status_code == 200
    assert "S256" in asm.json()["code_challenge_methods_supported"]

    # 2. Dynamic Client Registration
    reg = client.post("/oauth/register", json={
        "client_name": "Claude Custom Connector",
        "redirect_uris": ["https://claude.ai/api/mcp/auth_callback"],
    })
    assert reg.status_code == 201
    client_id = reg.json()["client_id"]

    # 3. PKCE S256 challenge
    verifier = "test-pkce-verifier-string-1234567890"
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")

    auth_get = client.get("/oauth/authorize", params={
        "client_id": client_id,
        "redirect_uri": "https://claude.ai/api/mcp/auth_callback",
        "response_type": "code",
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": "xyz",
    })
    assert auth_get.status_code == 200
    assert "Authorize Claude Custom Connector" in auth_get.text

    auth_post = client.post("/oauth/authorize", data={
        "client_id": client_id,
        "redirect_uri": "https://claude.ai/api/mcp/auth_callback",
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": "xyz",
        "email": email,
        "password": "password123",
    }, follow_redirects=False)
    assert auth_post.status_code == 302
    loc = auth_post.headers["location"]
    assert "code=" in loc
    code = loc.split("code=")[1].split("&")[0]

    # 4. Exchange code + verifier for access token
    tok = client.post("/oauth/token", data={
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": "https://claude.ai/api/mcp/auth_callback",
        "client_id": client_id,
        "code_verifier": verifier,
    })
    assert tok.status_code == 200
    assert tok.json()["token_type"] == "Bearer"
    assert "access_token" in tok.json()


def test_mcp_token_lifecycle_and_revocation(client):
    headers, _ = register_and_login(client, f"tok_{uuid.uuid4().hex[:6]}@test.com", "Token User")

    created = client.post("/api/auth/mcp-tokens", json={"name": "Claude Desktop", "expires_days": 30}, headers=headers)
    assert created.status_code == 201
    data = created.json()
    assert data["raw_token"].startswith("sp_mcp_")
    token_id = data["id"]

    listed = client.get("/api/auth/mcp-tokens", headers=headers)
    assert listed.status_code == 200
    assert any(t["id"] == token_id and not t["is_revoked"] for t in listed.json())

    revoked = client.delete(f"/api/auth/mcp-tokens/{token_id}", headers=headers)
    assert revoked.status_code == 204

    listed_after = client.get("/api/auth/mcp-tokens", headers=headers)
    assert any(t["id"] == token_id and t["is_revoked"] for t in listed_after.json())


def test_mcp_401_and_demo_store_seed(client):
    from app.db.seed_demo import DEMO_SLUG
    from app.models.models import Store, Product

    # Seed demo store into test DB
    db = TestingSessionLocal()
    try:
        if not db.query(Store).filter(Store.slug == DEMO_SLUG).first():
            from app.auth.auth import hash_password
            from app.models.models import User
            from app.db.seed_demo import DEMO_EMAIL, DEMO_PRODUCTS
            u = User(name="Demo", email=DEMO_EMAIL, hashed_password=hash_password("DemoOnly!123"))
            db.add(u)
            db.flush()
            s = Store(user_id=u.id, name="Urban Essentials", description="Demo", slug=DEMO_SLUG, is_published=True)
            db.add(s)
            db.flush()
            for item in DEMO_PRODUCTS:
                db.add(Product(store_id=s.id, **item))
            db.commit()
    finally:
        db.close()

    # Demo storefront has 6 products publicly
    store_res = client.get(f"/api/storefront/{DEMO_SLUG}")
    assert store_res.status_code == 200
    prods_res = client.get(f"/api/storefront/{DEMO_SLUG}/products")
    assert prods_res.status_code == 200
    assert len(prods_res.json()) == 6

    # Unauthenticated /mcp/ returns 401 with WWW-Authenticate resource_metadata
    unauth = client.post("/mcp/", json={"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert unauth.status_code == 401
    assert "resource_metadata=" in unauth.headers.get("www-authenticate", "")
