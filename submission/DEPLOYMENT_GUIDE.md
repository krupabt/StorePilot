# StorePilot — Deployment Guide

## 1. Supabase PostgreSQL
1. Create a project in [Supabase](https://supabase.com).
2. Copy the PostgreSQL connection string (`postgresql://postgres:<password>@db.<project-ref>.supabase.co:5432/postgres`).
3. Tables are created automatically on FastAPI startup via `Base.metadata.create_all(bind=engine)` and the `Urban Essentials` demo store is seeded idempotently.

## 2. Backend + MCP Server (Render)
1. Push the `StorePilot` repository to GitHub.
2. On [Render](https://render.com), create a **Web Service** using `backend/render.yaml` (`rootDir: backend`).
3. Configure environment variables:
   - `DATABASE_URL`: Supabase PostgreSQL connection string
   - `SECRET_KEY`: Random 32+ character secret
   - `MCP_SECRET_KEY`: Random 32+ character secret
   - `FRONTEND_URL`: Your deployed Vercel URL (e.g. `https://storepilot.vercel.app`)
   - `BACKEND_URL`: Your Render service URL (e.g. `https://storepilot-api.onrender.com`)
4. Verify:
   - `GET https://<render-url>/api/health` → `{"status": "healthy", "service": "StorePilot API"}`
   - `GET https://<render-url>/docs` → Swagger UI
   - `GET https://<render-url>/.well-known/oauth-protected-resource` → OAuth 2.1 PRM JSON
   - `POST https://<render-url>/mcp/` → `401` with `WWW-Authenticate` header (when unauthenticated)

## 3. Frontend (Vercel)
1. Import the GitHub repository in [Vercel](https://vercel.com) with **Root Directory** = `frontend`.
2. Set `VITE_API_URL` = `https://<render-url>`.
3. Deploy. `frontend/vercel.json` handles SPA rewrites so refreshing `/dashboard/*` or `/store/*` works cleanly.
