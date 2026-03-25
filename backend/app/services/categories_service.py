from __future__ import annotations

from app.services.base import BaseService
from app.schemas.category import CategoryStats


class CategoriesService(BaseService):
    async def list_categories(self, limit: int) -> list[CategoryStats]:
        assert self.db is not None
        return await self.db.categories.list_with_publications_count(limit=limit)

