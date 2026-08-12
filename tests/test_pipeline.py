import pytest
from pydantic import ValidationError

from app.pipeline import fingerprint, ingest, normalize
from app.schemas import JobInput


def job(**overrides):
    data = {"source": "test", "title": " Software  Engineer ", "company": "ACME",
            "location": "New York, NY", "workplace_type": "REMOTE", "skills": ["Python", "python"]}
    data.update(overrides)
    return JobInput(**data)


def test_normalizes_fields():
    record = normalize(job())
    assert record.title == "Software Engineer"
    assert record.workplace_type == "remote"
    assert record.skills == "python"


def test_fingerprint_ignores_case_and_punctuation():
    assert fingerprint(job()) == fingerprint(job(title="software-engineer", company="Acme"))


def test_ingest_deduplicates(db):
    result = ingest(db, [job(), job(source="another")])
    assert result.inserted == 1
    assert result.duplicates == 1


def test_rejects_invalid_salary_range():
    with pytest.raises(ValidationError):
        job(salary_min=200_000, salary_max=100_000)
