# Task Management REST API

A production-style REST API built with **Python, FastAPI, SQLAlchemy and PostgreSQL**, with
**JWT authentication**, **PyTest** coverage, a **Docker** image and a **GitHub Actions** CI pipeline.

[![CI](https://github.com/OWNER/fastapi-task-api/actions/workflows/ci.yml/badge.svg)](https://github.com/OWNER/fastapi-task-api/actions/workflows/ci.yml)

## Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Framework | FastAPI, Uvicorn |
| ORM | SQLAlchemy 2.0 (typed `Mapped[]` models) |
| Database | PostgreSQL (SQLite for tests) |
| Validation | Pydantic v2 |
| Auth | JWT bearer tokens, PBKDF2-SHA256 password hashing |
| Testing | PyTest, FastAPI TestClient |
| Packaging | Docker, docker-compose |
| CI | GitHub Actions |

## Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | no | Liveness probe |
| POST | `/auth/register` | no | Create a user |
| POST | `/auth/token` | no | Exchange credentials for a JWT |
| GET | `/tasks` | yes | List tasks (`?status=`, `?limit=`, `?offset=`) |
| POST | `/tasks` | yes | Create a task |
| GET | `/tasks/{id}` | yes | Read one task |
| PATCH | `/tasks/{id}` | yes | Partially update a task |
| DELETE | `/tasks/{id}` | yes | Delete a task |

Interactive docs: `http://127.0.0.1:8000/docs`

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run the tests

```bash
pytest -v
```

The suite runs against a temporary SQLite database — no Postgres needed.

## Run with Docker + PostgreSQL

```bash
docker compose up --build
```

## Design notes

- **Layered structure** — `routers/` (HTTP) → `crud.py` (data access) → `models.py` (ORM), so HTTP
  concerns never leak into persistence code.
- **Pydantic v2 schemas** validate every request body and response, so no password hash can escape.
- **Ownership isolation** — every task query is filtered by `owner_id`; another user's task returns
  404 rather than 403, so the API never reveals that an id exists.
- **Config from environment** — 12-factor style settings, so the same image runs locally, in CI and
  in a container with Postgres.
