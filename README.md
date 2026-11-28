# StorePilot

**Your store. Your business. Managed with Claude.**

StorePilot is a SaaS commerce platform that lets small business owners create, publish, and manage online stores using Claude over the Model Context Protocol (MCP) — with zero embedded AI API calls and zero AI inference costs.

## Architecture
- **Frontend**: React, Vite, Tailwind CSS, Recharts, Lucide React (`frontend/`)
- **Backend**: Python, FastAPI, SQLAlchemy (`backend/`)
- **Database**: Supabase PostgreSQL (SQLite supported for isolated local testing)
- **MCP Server**: Official Python MCP SDK (`mcp`) with Streamable HTTP mounted at `/mcp/`

## Local Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
- API Docs (Swagger): `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/api/health`
- MCP Endpoint: `http://localhost:8000/mcp/`

### Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
- Frontend URL: `http://localhost:5173`

## Running Tests
```bash
cd backend
python -m pytest -v tests/test_storepilot.py
```
