from __future__ import annotations

from app.services.base import BaseService
from app.schemas.publication import PublicationListItem


class PopularService(BaseService):
    async def popular_publications(self, limit: int) -> list[PublicationListItem]:
        assert self.db is not None
        try:
            return await self.db.publications.list_most_viewed(limit=limit)
        except Exception:
            return []

