from collections.abc import Generator
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlmodel import Session, SQLModel, create_engine, select
from sqlalchemy.pool import StaticPool

from app.api.deps import get_session
from app.main import app
from app.models import HealthData, HealthMetric, User


@pytest.fixture
def database() -> Generator[Engine, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    yield engine
    SQLModel.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(database: Engine) -> Generator[TestClient, None, None]:
    previous_override = app.dependency_overrides.get(get_session)

    def override_session() -> Generator[Session, None, None]:
        with Session(database) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_session, None)
        else:
            app.dependency_overrides[get_session] = previous_override


def test_create_and_get_user(client: TestClient, database: Engine) -> None:
    response = client.post(
        "/api/v1/users",
        json={"username": "alice", "password": "optional-password"},
    )

    assert response.status_code == 201
    assert set(response.json()) == {"id", "username", "createdAt"}
    assert response.json()["username"] == "alice"

    with Session(database) as session:
        user = session.exec(select(User).where(User.username == "alice")).one()
        assert user.password is not None
        assert user.password.startswith("scrypt$16384$8$1$")
        assert user.password != "optional-password"

    retrieved = client.get("/api/v1/users/alice")
    assert retrieved.status_code == 200
    assert retrieved.json() == response.json()


def test_user_validation_error_shape(client: TestClient) -> None:
    response = client.post("/api/v1/users", json={"username": "  "})

    assert response.status_code == 400
    assert response.json()["status"] == 400
    assert response.json()["error"] == "Bad Request"
    assert response.json()["fieldErrors"] == {"username": "must not be blank"}


@pytest.mark.parametrize(
    ("payload", "field"),
    [
        ({"username": "a" * 101}, "username"),
        ({"username": "alice", "password": "p" * 256}, "password"),
    ],
)
def test_user_validation_limits(
    client: TestClient,
    payload: dict[str, str],
    field: str,
) -> None:
    response = client.post("/api/v1/users", json=payload)

    assert response.status_code == 400
    assert field in response.json()["fieldErrors"]


def test_duplicate_user_returns_conflict(client: TestClient) -> None:
    client.post("/api/v1/users", json={"username": "alice"})

    response = client.post("/api/v1/users", json={"username": "alice"})

    assert response.status_code == 409
    assert response.json()["error"] == "Conflict"


def test_combined_registration_stores_csv(client: TestClient, database: Engine) -> None:
    response = client.post(
        "/api/v1/users",
        data={"username": "alice"},
        files={"file": ("health.CSV", b"date,steps\n2026-12-01,123", "text/csv")},
    )

    assert response.status_code == 201
    assert response.json()["username"] == "alice"

    with Session(database) as session:
        user = session.exec(select(User).where(User.username == "alice")).one()
        health_data = session.exec(
            select(HealthData).where(HealthData.user_id == user.id),
        ).one()
        assert health_data.raw_csv == b"date,steps\n2026-12-01,123"
        assert health_data.status == "PENDING"


@pytest.mark.parametrize(
    ("filename", "content"),
    [("health.txt", b"not csv"), ("health.csv", b"")],
)
def test_combined_registration_rejects_invalid_files(
    client: TestClient,
    filename: str,
    content: bytes,
) -> None:
    response = client.post(
        "/api/v1/users",
        data={"username": "alice"},
        files={"file": (filename, content, "text/csv")},
    )

    assert response.status_code == 400
    assert response.json()["message"] == "File must be a non-empty CSV"
    assert client.get("/api/v1/users/alice").status_code == 404


def test_malformed_multipart_returns_structured_upload_error(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/users",
        content=b"not a multipart body",
        headers={"content-type": "multipart/form-data"},
    )

    assert response.status_code == 400
    assert response.json()["error"] == "Bad Request"
    assert response.json()["message"] == "File must be a non-empty CSV"


def test_health_data_upload_conflict_and_ordered_metrics(
    client: TestClient,
    database: Engine,
) -> None:
    client.post("/api/v1/users", json={"username": "alice"})
    upload = client.post(
        "/api/v1/users/alice/health-data",
        files={"file": ("health.csv", b"date,steps\n2026-12-01,123", "text/csv")},
    )

    assert upload.status_code == 201
    assert upload.json()["status"] == "PENDING"
    assert upload.json()["processingCompletedAt"] is None
    assert upload.json()["errorMessage"] is None

    conflict = client.post(
        "/api/v1/users/alice/health-data",
        files={"file": ("second.csv", b"date,steps\n2026-12-02,456", "text/csv")},
    )
    assert conflict.status_code == 409

    with Session(database) as session:
        health_data = session.exec(select(HealthData)).one()
        session.add_all(
            [
                HealthMetric(
                    health_data_id=health_data.id,
                    metric_type="sleep",
                    measured_at=datetime(2026, 12, 2, tzinfo=UTC),
                    value=7.5,
                    attributes={"unit": "hours"},
                ),
                HealthMetric(
                    health_data_id=health_data.id,
                    metric_type="steps",
                    measured_at=datetime(2026, 12, 1, tzinfo=UTC),
                    value=5234,
                    attributes={"unit": "count"},
                ),
            ],
        )
        session.commit()

    metrics = client.get("/api/v1/users/alice/health-data/metrics")
    assert metrics.status_code == 200
    assert [metric["metricType"] for metric in metrics.json()] == ["steps", "sleep"]
    assert metrics.json()[0]["attributes"] == {"unit": "count"}


def test_metrics_empty_for_existing_user_and_unknown_user_is_not_found(
    client: TestClient,
) -> None:
    client.post("/api/v1/users", json={"username": "alice"})

    assert client.get("/api/v1/users/alice/health-data/metrics").json() == []
    not_found = client.get("/api/v1/users/missing/health-data/metrics")
    assert not_found.status_code == 404
    assert not_found.json()["message"] == "User missing not found"


def test_user_collection_get_is_not_implemented(client: TestClient) -> None:
    assert client.get("/api/v1/users").status_code == 405


def test_user_registration_openapi_documents_both_content_types(
    client: TestClient,
) -> None:
    operation = client.get("/openapi.json").json()["paths"]["/api/v1/users"]["post"]
    content = operation["requestBody"]["content"]

    assert set(content) == {"application/json", "multipart/form-data"}
    assert {"username", "password"} <= set(
        content["application/json"]["schema"]["properties"],
    )
    assert content["multipart/form-data"]["schema"]["required"] == [
        "username",
        "file",
    ]
