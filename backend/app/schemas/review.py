from datetime import datetime
from pydantic import BaseModel


class ReviewCreate(BaseModel):
    author_id: int
    publication_id: int
    text: str
    rating: int


class ReviewRead(BaseModel):
    id: str
    publication_id: int
    author_id: int
    author_full_name: str | None = None
    text: str
    rating: int
    created_at: datetime
    updated_at: datetime

class ReviewUpdate(BaseModel):
    text: str | None = None
    rating: int | None = None
    updated_at: datetime