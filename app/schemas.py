from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class JobInput(BaseModel):
    source: str = Field(min_length=1, max_length=80)
    source_id: str | None = None
    title: str = Field(min_length=1, max_length=255)
    company: str = Field(min_length=1, max_length=255)
    location: str = Field(default="Unknown", max_length=255)
    workplace_type: str = "unknown"
    salary_min: float | None = Field(default=None, ge=0)
    salary_max: float | None = Field(default=None, ge=0)
    description: str = ""
    skills: list[str] = Field(default_factory=list)
    posted_at: datetime | None = None

    @model_validator(mode="after")
    def validate_salary(self):
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_min > self.salary_max
        ):
            raise ValueError("salary_min cannot exceed salary_max")
        return self


class JobOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source: str
    title: str
    company: str
    location: str
    workplace_type: str
    salary_min: float | None
    salary_max: float | None
    skills: list[str]
    posted_at: datetime | None


class IngestResult(BaseModel):
    received: int
    inserted: int
    duplicates: int
