# Your Health Your Data
A direct and simple way to get analysis of your health data from various sources (currently samsung health). Enables advanced data visualizations, metrics and  anonymous AI insights.

## Run the full stack with Docker Compose

From the repository root, build and start the frontend, backend, and PostgreSQL:

```powershell
docker compose up --build -d
```

The frontend is at <http://localhost:5173>, the backend API and docs are at
<http://localhost:8080> and <http://localhost:8080/docs>, and PostgreSQL is
available on port 5432. Compose runs the Alembic migrations before starting the
backend. The PostgreSQL database uses the `healthdatadb` database and
`healthdatauser` account.

The default PostgreSQL password (`123456`) matches the existing local
development setup. Override it before starting Compose in PowerShell:

```powershell
$env:POSTGRES_PASSWORD = "your-local-password"
docker compose up --build -d
```

Use `docker compose down` to stop the stack without deleting the database
volume. `docker compose down -v` also deletes the database data.
