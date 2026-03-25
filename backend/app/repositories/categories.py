from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.categorys import Category
from app.models.publication import PublicationOrm
from app.schemas.category import CategoryStats
from app.repositories.base import BaseRepository


class CategoriesRepository(BaseRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_with_publications_count(self, limit: int | None = None) -> list[CategoryStats]:
        stmt = (
            select(
                Category.id,
                Category.name,
                func.count(PublicationOrm.id).label("publications_count"),
            )
            .select_from(Category)
            .join(
                PublicationOrm,
                PublicationOrm.category_id == Category.id,
                isouter=True,
            )
            .group_by(Category.id, Category.name)
            .order_by(func.count(PublicationOrm.id).desc(), Category.name.asc())
        )
        if limit:
            stmt = stmt.limit(limit)

        result = await self.session.execute(stmt)
        return [
            CategoryStats(id=row.id, name=row.name, publications_count=int(row.publications_count))
            for row in result.all()
        ]

    async def get_or_create_id_by_name(self, name: str) -> int:
        stmt = select(Category.id).where(Category.name == name).limit(1)
        result = await self.session.execute(stmt)
        row = result.first()
        if row:
            return int(row.id)

        self.session.add(Category(name=name, description=None))
        await self.session.flush()
        # SQLAlchemy will populate identity after flush
        # (we re-query to avoid relying on relationship state)
        result2 = await self.session.execute(stmt)
        created = result2.scalar_one()
        return int(created)

