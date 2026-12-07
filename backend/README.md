# Backend API

The backend is a FastAPI application managed with [uv](https://docs.astral.sh/uv/).

## Windows development

Install uv. From the repository root, start PostgreSQL; then run the backend
commands from the `backend` directory in PowerShell:

```powershell
docker compose up -d db
```

From the `backend` directory:

```powershell
uv sync
uv run alembic upgrade head
uv run fastapi dev
```

The API is available at <http://localhost:8000>. Interactive API documentation is
at <http://localhost:8000/docs>. To use the frontend's API proxy, run
`uv run fastapi dev --port 8080`.

The local database is `healthdatadb`, using `healthdatauser` and the development
password `123456`. `GET /health/database` checks the backend's database connection
and returns HTTP 503 if it cannot connect. The SQLModel engine and session helper
are in `app/core/database.py` and `app/api/deps.py`. Set `DATABASE_URL` to
override the connection string.
To change the local database password, set `POSTGRES_PASSWORD` when starting
Compose and use the same password in `DATABASE_URL`.
The Alembic migration creates the users, health data, and health metrics tables
from the previous Java project's Flyway scripts; the migration files are under
`app/alembic/`. Run `uv run alembic upgrade head` after starting PostgreSQL to
apply it.

Run the tests with:

```powershell
uv run pytest
```

## Linux deployment with Docker

Build and run the container from the `backend` directory:

```sh
docker build -t health-data-analysis-api .
docker run --rm -p 8080:8080 health-data-analysis-api
```

The container listens on port 8080. The `/health` endpoint can be used for a basic
health check.

## Implemented API routes

- `POST /api/v1/users` creates a user from JSON or registers a user with a CSV
  upload using multipart form data.
- `GET /api/v1/users/{username}` retrieves a user.
- `POST /api/v1/users/{username}/health-data` uploads one CSV for an existing user.
- `GET /api/v1/users/{username}/health-data/metrics` lists metrics in
  measurement-time order.

Passwords supplied during JSON user creation are stored as salted scrypt hashes.

CSV uploads currently support Samsung Health heart-rate exports. Valid rows are
added to `health_metrics` using `start_time` (converted to UTC with
`time_offset`), `heart_rate`, and the source label `Samsung Health`; invalid
data rows are skipped, while an unsupported metric type is rejected. The
original CSV bytes are retained.
