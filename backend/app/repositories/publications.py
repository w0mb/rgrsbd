import json

from sqlalchemy import update, select, insert, delete

from app.models.categorys import Category

from app.models.publication import PublicationOrm
from app.repositories.base import BaseRepository
from app.repositories.mappers.mappers import Publication
from app.schemas.publication import PublicationCreate, PublicationListItem


class PublicationsRepository(BaseRepository):
    model = PublicationOrm
    mapper = Publication

    async def increment_views(self, **kwargs):
        stmt = (
            update(PublicationOrm)
            .filter_by(**kwargs)
            .values(views=PublicationOrm.views + 1)
            .returning(PublicationOrm.views)
        )
        res = await self.session.execute(stmt)
        new_views = res.scalar_one()
        await self.session.commit()
        return int(new_views)

    async def get_publication_content(self, publication_id: int) -> tuple[str | None, list[str]]:
        content_stmt = (
            select(PublicationOrm.description, PublicationOrm.photos_json)
            .where(PublicationOrm.id == publication_id)
        )
        content_row = (await self.session.execute(content_stmt)).mappings().first()
        if content_row is None:
            return None, []

        description_html = content_row.get("description")
        raw_photos = content_row.get("photos_json")
        photos: list[str] = []
        if raw_photos:
            try:
                parsed = json.loads(raw_photos)
                if isinstance(parsed, list):
                    photos = [str(x) for x in parsed if x is not None]
            except Exception:
                photos = []
        return description_html, photos

    async def create_with_relations(self, data: PublicationCreate, author_id: int) -> PublicationListItem:
        category_stmt = select(Category.id).where(Category.name == data.category_name).limit(1)
        category_res = await self.session.execute(category_stmt)
        category_row = category_res.first()
        if category_row:
            category_id = int(category_row.id)
        else:
            new_category_stmt = insert(Category).values(name=data.category_name).returning(Category.id)
            category_id = int((await self.session.execute(new_category_stmt)).scalar_one())

        ins_stmt = (
            insert(PublicationOrm)
            .values(
                title=data.title,
                kind=data.kind,
                category_id=category_id,
                editor_id=author_id,
                published_date=data.published_date,
                description=data.description,
                photos_json=json.dumps(data.photos or [], ensure_ascii=False),
            )
            .returning(PublicationOrm.id)
        )
        publication_id = int((await self.session.execute(ins_stmt)).scalar_one())
        return await self.get_one(id=publication_id)

    async def update_owned(self, publication_id: int, author_id: int, data: PublicationCreate) -> PublicationListItem | None:
        existing = await self.get_one_or_none(id=publication_id, editor_id=author_id)
        if existing is None:
            return None

        category_stmt = select(Category.id).where(Category.name == data.category_name).limit(1)
        category_res = await self.session.execute(category_stmt)
        category_row = category_res.first()
        if category_row:
            category_id = int(category_row.id)
        else:
            new_category_stmt = insert(Category).values(name=data.category_name).returning(Category.id)
            category_id = int((await self.session.execute(new_category_stmt)).scalar_one())

        update_stmt = (
            update(PublicationOrm)
            .where(PublicationOrm.id == publication_id, PublicationOrm.editor_id == author_id)
            .values(
                title=data.title,
                kind=data.kind,
                category_id=category_id,
                published_date=data.published_date,
                description=data.description,
                photos_json=json.dumps(data.photos or [], ensure_ascii=False),
            )
        )
        await self.session.execute(update_stmt)
        return await self.get_one(id=publication_id)

    async def delete_owned(self, publication_id: int, author_id: int) -> bool:
        delete_stmt = delete(PublicationOrm).where(
            PublicationOrm.id == publication_id, PublicationOrm.editor_id == author_id
        )
        result = await self.session.execute(delete_stmt)
        return (result.rowcount or 0) > 0

    async def list_most_viewed(self, limit: int = 10) -> list[PublicationListItem]:
        stmt = select(PublicationOrm).order_by(PublicationOrm.views.desc(), PublicationOrm.id.desc()).limit(limit)
        result = await self.session.execute(stmt)
        return [self.mapper.map_to_domain_entity(model) for model in result.scalars().all()]