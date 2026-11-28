from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.database import engine, Base

# Import all models so Base.metadata knows about them
import app.models.models  # noqa: F401

from app.api.auth_routes import router as auth_router
from app.api.store_routes import router as store_router
from app.api.product_routes import router as product_router
from app.api.order_routes import router as order_router
from app.api.storefront_routes import router as storefront_router
from app.api.analytics_routes import router as analytics_router
from app.api.activity_routes import router as activity_router
from app.api.oauth_routes import router as oauth_router
from app.db.seed_demo import seed_demo_store
from app.mcp_server.server import mcp
from app.mcp_server.mcp_auth import McpAuthMiddleware

settings = get_settings()
mcp_app = McpAuthMiddleware(mcp.streamable_http_app())


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create all tables, seed demo store, and run MCP session manager
    Base.metadata.create_all(bind=engine)
    seed_demo_store()
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="StorePilot API", lifespan=lifespan)

# CORS
origins = [
    settings.FRONTEND_URL,
    "http://localhost:5173",
    "http://localhost:3000",
]
# Deduplicate while preserving order
seen = set()
unique_origins = []
for o in origins:
    if o not in seen:
        seen.add(o)
        unique_origins.append(o)

app.add_middleware(
    CORSMiddleware,
    allow_origins=unique_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(store_router)
app.include_router(product_router)
app.include_router(order_router)
app.include_router(storefront_router)
app.include_router(analytics_router)
app.include_router(activity_router)
app.include_router(oauth_router)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "StorePilot API"}


# Mount official MCP Streamable HTTP server at /mcp
app.mount("/mcp", mcp_app)
