# Distributed Job Analytics Pipeline

A backend/data-engineering portfolio project that ingests heterogeneous job postings, validates and normalizes them, removes duplicates, persists clean records, and serves analytics through FastAPI.

## Architecture

`JSON/API sources → Pydantic validation → normalization → fingerprint deduplication → PostgreSQL → analytics API`

## Run with Docker

```bash
docker compose up --build
```

Open `http://localhost:8000/docs`. Load the contents of `sample_data/jobs.json` into `POST /jobs/ingest`, then explore the analytics routes.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.api:app --reload
```

Without `DATABASE_URL`, local development uses SQLite. Docker Compose uses PostgreSQL.

## API

- `GET /health`
- `POST /jobs/ingest`
- `GET /jobs`
- `GET /analytics/top-companies`
- `GET /analytics/workplace-types`
- `GET /analytics/salary-by-location`

## Engineering decisions

- A deterministic SHA-256 fingerprint over normalized title, company, and location catches duplicates across sources.
- Nested transactions isolate uniqueness conflicts so one duplicate does not discard the batch.
- Pydantic rejects malformed salary ranges before database writes.
- A composite company/location index supports common analytics filters.
- SQLite keeps onboarding simple; PostgreSQL is the production target.

## Next milestones

1. Add real public API and CSV source adapters with retry/backoff.
2. Track ingestion runs, rejected records, and data-quality metrics.
3. Add Alembic migrations and keyset pagination.
4. Implement skill-frequency analytics with a normalized skill table.
5. Add Spark transformations and benchmark them against the current implementation.
