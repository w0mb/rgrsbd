from datetime import datetime
from beanie import Document
from pydantic import Field


class Review(Document):
    publication_id: int = Field(..., description="ID публикации (PostgreSQL)")
    author_id: int = Field(description="id Автора отзыва")
    text: str = Field(..., min_length=1, description="Текст отзыва")
    rating: int = Field(..., ge=1, le=5, description="Оценка 1..5")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)