# StorePilot Deployment Guide

## 1. Database (Supabase PostgreSQL)
1. Create a new project in [Supabase](https://supabase.com).
2. Copy the PostgreSQL connection string (`postgresql://postgres:...@db.<ref>.supabase.co:5432/postgres`).

## 2. Backend + MCP Server (Render)
1. Push this repository to GitHub.
2. Create a new **Web Service** on [Render](https://render.com) pointing to `backend/` (or use `backend/render.yaml`).
3. Set environment variables:
   - `DATABASE_URL`: Your Supabase PostgreSQL URL
   - `SECRET_KEY`: Random secure secret
   - `FRONTEND_URL`: Your deployed Vercel URL (e.g. `https://storepilot.vercel.app`)
   - `MCP_SECRET_KEY`: Random secure secret
4. Verify `/api/health` returns `{"status": "healthy", "service": "StorePilot API"}`.
5. Your public HTTPS MCP endpoint will be `https://<your-service>.onrender.com/mcp/`.

## 3. Frontend (Vercel)
1. Import the repository in [Vercel](https://vercel.com) with **Root Directory** set to `frontend`.
2. Set `VITE_API_URL` to your Render backend URL (`https://<your-service>.onrender.com`).
3. `frontend/vercel.json` is preconfigured with SPA rewrites so client-side routes work on refresh.
