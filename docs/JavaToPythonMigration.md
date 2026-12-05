# What this document is

Rest of the doc is an AI generated writeup of functionality as it stands before rewrite from Java/SpringBoot to Python/FastAPI, with future functionality being written in Python. May delete this document once Python version is fully functional. Logic of the change is partly to get practice in Python, partly AI models might be better at Python, as I ran into problems quickly iterating in Java.

# Backend migration reference

This document describes the current Spring Boot API and persistence behavior as a reference for a future FastAPI/Python implementation. It records the existing contract; it does not prescribe a Python architecture.

## Current backend responsibilities

- Create users and retrieve a user by username.
- Accept one CSV upload per user, store its raw bytes, and mark the upload `PENDING`.
- Return health metrics for a user, ordered by measurement time ascending.
- Persist data in PostgreSQL. Flyway owns the schema; Hibernate validates it at startup.
- Return structured errors for not-found, conflict, invalid-file, and user-validation failures.

CSV uploads are not parsed by the current upload flow. The database has fields for processing status, completion time, and error message, and it stores health metrics, but this API does not expose a processing endpoint or a metrics-write endpoint.

## API conventions

- Base path: `/api-v1`
- JSON properties use camelCase.
- Timestamps are ISO-8601 instants (for example, `2026-12-04T12:30:00Z`).
- Examples below show response bodies without whitespace formatting guarantees.

## Endpoints

### `POST /api-v1/users`

Creates a user.

**Request:** `Content-Type: application/json`

```json
{
  "username": "alice",
  "password": "optional-password"
}
```

`username` is required, must not be blank, and is limited to 100 characters. `password` is optional and limited to 255 characters.

**Success:** `201 Created`

```json
{
  "id": 1,
  "username": "alice",
  "createdAt": "2026-12-04T12:30:00Z"
}
```

The password is not included in the response.

### `GET /api-v1/users/{username}`

Returns the user matching the path username.

**Success:** `200 OK`

```json
{
  "id": 1,
  "username": "alice",
  "createdAt": "2026-12-04T12:30:00Z"
}
```

**Failure:** `404 Not Found` if the username does not exist.

### `POST /api-v1/users` (multipart CSV registration)

Creates a user and uploads their CSV in one request. The multipart parts are `username` and `file`.

**Request:** `Content-Type: multipart/form-data`

| Part | Value |
| --- | --- |
| `username` | User's username as text |
| `file` | Non-empty CSV file; filename must end in `.csv` (case-insensitive) |

**Success:** `201 Created`

```json
{
  "id": 1,
  "username": "alice",
  "createdAt": "2026-12-04T12:30:00Z"
}
```

The upload is stored with status `PENDING`; the response is the user response, not the health-data response. If username creation or upload fails, the operation runs transactionally.

### `POST /api-v1/users/{username}/health-data`

Uploads CSV health data for an existing user.

**Request:** `Content-Type: multipart/form-data`

| Part | Value |
| --- | --- |
| `file` | Non-empty CSV file; filename must end in `.csv` (case-insensitive) |

**Success:** `201 Created`

```json
{
  "id": 42,
  "status": "PENDING",
  "uploadedAt": "2026-12-04T12:30:00Z",
  "processingCompletedAt": null,
  "errorMessage": null
}
```

Only one health-data upload is allowed per user. CSV contents are stored as bytes without parsing in this request.

### `GET /api-v1/users/{username}/health-data/metrics`

Returns the user's stored metrics in ascending `measuredAt` order.

**Success:** `200 OK`

```json
[
  {
    "id": 7,
    "metricType": "steps",
    "source": "samsung_health",
    "measuredAt": "2026-12-03T08:00:00Z",
    "value": 5234.0,
    "attributes": {
      "unit": "count"
    },
    "createdAt": "2026-12-04T12:30:00Z"
  }
]
```

Returns `[]` when the user has no metrics. Returns `404 Not Found` if the user does not exist.

### Unsupported route

`GET /api-v1/users` is not implemented and returns `405 Method Not Allowed`.

## Error responses

Not-found, conflict, and invalid-file errors use this shape:

```json
{
  "timestamp": "2026-12-04T12:30:00Z",
  "status": 404,
  "error": "Not Found",
  "message": "User alice not found"
}
```

Relevant status codes:

| Status | Meaning |
| --- | --- |
| `400 Bad Request` | Invalid/empty/non-CSV upload, or request validation failure |
| `404 Not Found` | User does not exist |
| `409 Conflict` | Username already exists, or user already has health data |

User JSON validation failures include a `fieldErrors` object:

```json
{
  "timestamp": "2026-12-04T12:30:00Z",
  "status": 400,
  "error": "Bad Request",
  "message": "Validation failed",
  "fieldErrors": {
    "username": "must not be blank"
  }
}
```

## Data model and migration notes

- `users`: generated ID, unique username (maximum 100 characters), nullable password, and database-generated creation timestamp.
- The current user service assigns the supplied password directly to the entity; no password hashing is shown in this backend. Decide the intended password-handling behavior explicitly during migration rather than assuming it is protected.
- `health_data`: one row per user, raw CSV bytes, upload timestamp, status, optional processing completion timestamp, and optional error message.
- `health_metrics`: metric type, optional source, measured timestamp, optional numeric value, optional JSON attributes, and creation timestamp. Metrics reference health data and are deleted with it.
- Health-data statuses currently defined: `PENDING`, `PARSING`, `COMPLETED`, `FAILED`, and `PARTIAL`.
- Existing schema changes are in `src/main/resources/db/migration`. A Python replacement should preserve the current PostgreSQL schema and existing data rather than recreate tables on startup.

## Migration compatibility checklist

- Keep all paths, HTTP methods, status codes, multipart field names, JSON field names, and response shapes above.
- Preserve validation limits, CSV filename/empty-file checks, uniqueness rules, and one-upload-per-user behavior.
- Preserve metrics ordering and empty-list behavior.
- Preserve timestamps as UTC instants and status values as uppercase strings.
- Keep error status and body fields compatible, including `fieldErrors` for user validation.
- Retain the current PostgreSQL tables and Flyway history/data when changing frameworks; coordinate any schema changes separately.
