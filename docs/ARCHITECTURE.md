# Architecture

## Data flow

```text
source adapters
     │
     ▼
Pydantic validation ──► rejected-record tracking (roadmap)
     │
     ▼
canonical normalization
     │
     ▼
SHA-256 identity fingerprint
     │
     ▼
PostgreSQL uniqueness boundary
     │
     ├──► jobs API
     └──► aggregate analytics API
```

## Boundaries

- API schemas reject malformed inputs before persistence.
- Pipeline functions own normalization and deduplication behavior.
- SQLAlchemy models define database constraints and indexes.
- Analytics queries execute aggregation in the database rather than loading entire tables into application memory.

## Tradeoffs

The current fingerprint uses normalized title, company, and location. It is deterministic and explainable, but may merge genuinely distinct roles with identical public fields. A production version should combine source identifiers, posting dates, description similarity, and a reviewable match score.

SQLite supports a zero-configuration local path. PostgreSQL is the intended production backend because it provides stronger concurrency, indexing, observability, and future partitioning options.

## Scale roadmap

1. Store immutable raw payloads and version transformation code.
2. Record ingestion runs, rejects, latency, and source-level quality metrics.
3. Partition large posting tables by posting date.
4. Move batch transformations to Spark and benchmark against the single-node path.
5. Add idempotent orchestration, retries with backoff, and dead-letter handling.
