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
uv run fastapi dev app/main.py --host 127.0.0.1 --port 8080
```

The API is available at <http://localhost:8080>. Interactive API documentation is at
<http://localhost:8080/docs>.

The local database is `healthdatadb`, using `healthdatauser` and the development
password `123456`. `GET /health/database` checks the backend's database connection
and returns HTTP 503 if it cannot connect. The SQLModel engine and session helper
are in `app/database.py`. Set `DATABASE_URL` to override the connection string.
To change the local database password, set `POSTGRES_PASSWORD` when starting
Compose and use the same password in `DATABASE_URL`.
The Alembic migration creates the users, health data, and health metrics tables
from the previous Java project's Flyway scripts. Run `uv run alembic upgrade head`
after starting PostgreSQL to apply it.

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
