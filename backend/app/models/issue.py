from datetime import datetime
from beanie import Document
from pydantic import Field


class Issue(Document):
    publication_id: int = Field(..., description="ID публикации (PostgreSQL)")
    issue_title: str = Field(..., min_length=1, description="Название выпуска")
    issue_date: datetime = Field(..., description="Дата выпуска")
    volume: str | None = Field(default=None, description="Том/номер (если есть)")
    created_at: datetime = Field(default_factory=datetime.utcnow)