from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, EmailStr

from app.schemas.issue import IssueRead
from app.schemas.review import ReviewRead

PublicationKind = Literal["newspaper", "magazine"]

class PublicationCreate(BaseModel):
    title: str
    kind: PublicationKind
    category_name: str
    editor_full_name: str
    editor_email: EmailStr
    # HTML-текст содержимого публикации
    description: str
    # Список ссылок на изображения (URL или относительные пути к статикам)
    photos: list[str] = []
    published_date: date

class Publication(PublicationCreate):
    id: int

class PublicationListItem(BaseModel):
    id: int
    author_id: int | None = None
    title: str
    kind: PublicationKind
    category_name: str
    editor_full_name: str
    published_date: date
    created_at: datetime | None = None
    updated_at: datetime | None = None
    avg_rating: float | None = None
    reviews_count: int = 0
    views: int = 0


class PublicationDetail(PublicationListItem):
    description: str | None = None
    photos: list[str] = []
    reviews_available: bool = True
    issues_available: bool = True
    issues: list[IssueRead]
    reviews: list[ReviewRead]