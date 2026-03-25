from datetime import datetime
from pydantic import BaseModel, Field


class IssueRead(BaseModel):
    id: str
    publication_id: int
    issue_title: str
    issue_date: datetime
    volume: str | None = None
    created_at: datetime


class IssueCreate(BaseModel):
    publication_id: int = Field(..., ge=1)
    issue_title: str = Field(..., min_length=1, max_length=300)
    issue_date: datetime
    volume: str | None = Field(default=None, max_length=50)