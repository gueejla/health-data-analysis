# AGENTS.md — health-data-analysis

## Project Overview
A direct and simple way to analyze health data from various sources
(currently Samsung Health). Provides advanced data visualizations,
metrics, and anonymous AI insights.

## Architecture
Full-stack monorepo with three top-level areas:

- `backend/` — Python 3.12 / FastAPI REST API (uv)
  - Application entry point: `app/main.py`
  - API routes and dependencies: `app/api/`
  - Database setup: `app/core/database.py`
  - Alembic migrations: `app/alembic/`
  - Dependencies and lockfile: `pyproject.toml`, `uv.lock`
  - Tests in `tests/`
  - Linux deployment: `Dockerfile`
- `frontend/` — React + TypeScript SPA (Vite)
  - API layer in `src/api/` (typed client)
  - Reusable components in `src/components/`
  - Route-level pages in `src/pages/` (home, dashboard, upload, about, 404)
  - Linting: ESLint + Prettier; Husky pre-commit hooks
- `scripts/` — cross-platform dev startup helpers (`dev.sh`, `dev.ps1`)

## Directory Map
```text
health-data-analysis/
├── backend/                          # FastAPI backend (uv)
│   ├── app/
│   │   ├── main.py
│   │   ├── api/                      # API router, dependencies, and routes
│   │   ├── core/database.py
│   │   └── alembic/                  # Database migrations
│   ├── pyproject.toml, uv.lock
│   ├── Dockerfile
│   └── tests/
├── frontend/                         # React + TS (Vite)
│   ├── package.json
│   ├── vite.config.ts
│   ├── eslint.config.js
│   └── src/
│       ├── App.tsx, main.tsx, index.html, index.css
│       ├── api/          # client.ts, types.ts, users.ts
│       ├── components/   # footer.tsx, navbar/navbar.tsx
│       └── pages/        # home, dashboard, upload, about, notFound
├── scripts/                          # dev.sh (bash), dev.ps1 (PowerShell)
├── docker-compose.yml                # Local service orchestration (e.g., DB)
├── README.md
└── LICENSE
