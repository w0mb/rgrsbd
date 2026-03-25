from pydantic import BaseModel


class CategoryStats(BaseModel):
    id: int
    name: str
    publications_count: int