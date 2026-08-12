import hashlib
import re

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import JobPosting
from app.schemas import IngestResult, JobInput


def clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def canonical(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", clean(value).lower()).strip()


def fingerprint(job: JobInput) -> str:
    identity = "|".join((canonical(job.title), canonical(job.company), canonical(job.location)))
    return hashlib.sha256(identity.encode()).hexdigest()


def normalize(job: JobInput) -> JobPosting:
    workplace = canonical(job.workplace_type)
    if workplace not in {"remote", "hybrid", "onsite"}:
        workplace = "unknown"
    skills = sorted({canonical(skill) for skill in job.skills if canonical(skill)})
    return JobPosting(
        source=clean(job.source), source_id=job.source_id, title=clean(job.title),
        company=clean(job.company), location=clean(job.location) or "Unknown",
        workplace_type=workplace, salary_min=job.salary_min, salary_max=job.salary_max,
        description=clean(job.description), skills=",".join(skills),
        fingerprint=fingerprint(job), posted_at=job.posted_at,
    )


def ingest(db: Session, jobs: list[JobInput]) -> IngestResult:
    inserted = 0
    duplicates = 0
    for job in jobs:
        try:
            with db.begin_nested():
                db.add(normalize(job))
                db.flush()
            inserted += 1
        except IntegrityError:
            duplicates += 1
    db.commit()
    return IngestResult(received=len(jobs), inserted=inserted, duplicates=duplicates)
