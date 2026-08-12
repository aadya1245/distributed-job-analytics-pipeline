from collections.abc import Generator

from fastapi import Depends, FastAPI, Query
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import JobPosting
from app.pipeline import ingest
from app.schemas import IngestResult, JobInput, JobOutput

app = FastAPI(title="Distributed Job Analytics Pipeline", version="0.1.0")


@app.on_event("startup")
def create_tables() -> None:
    Base.metadata.create_all(engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def output(job: JobPosting) -> JobOutput:
    data = JobOutput.model_validate(job, from_attributes=True).model_dump()
    data["skills"] = [item for item in job.skills.split(",") if item]
    return JobOutput(**data)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/jobs/ingest", response_model=IngestResult)
def ingest_jobs(jobs: list[JobInput], db: Session = Depends(get_db)) -> IngestResult:
    return ingest(db, jobs)


@app.get("/jobs", response_model=list[JobOutput])
def list_jobs(limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)):
    jobs = db.scalars(select(JobPosting).order_by(desc(JobPosting.ingested_at)).limit(limit))
    return [output(job) for job in jobs]


@app.get("/analytics/top-companies")
def top_companies(limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    rows = db.execute(
        select(JobPosting.company, func.count(JobPosting.id).label("postings"))
        .group_by(JobPosting.company).order_by(desc("postings")).limit(limit)
    )
    return [{"company": company, "postings": postings} for company, postings in rows]


@app.get("/analytics/workplace-types")
def workplace_types(db: Session = Depends(get_db)):
    rows = db.execute(
        select(JobPosting.workplace_type, func.count(JobPosting.id)).group_by(JobPosting.workplace_type)
    )
    return [{"workplace_type": name, "postings": count} for name, count in rows]


@app.get("/analytics/salary-by-location")
def salary_by_location(db: Session = Depends(get_db)):
    midpoint = (JobPosting.salary_min + JobPosting.salary_max) / 2
    rows = db.execute(
        select(JobPosting.location, func.round(func.avg(midpoint), 2), func.count(JobPosting.id))
        .where(JobPosting.salary_min.is_not(None), JobPosting.salary_max.is_not(None))
        .group_by(JobPosting.location).order_by(desc(func.avg(midpoint)))
    )
    return [{"location": loc, "average_salary": avg, "postings": count} for loc, avg, count in rows]
