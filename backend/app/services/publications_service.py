from __future__ import annotations

import json
from typing import Any

from fastapi import HTTPException, Response

from app.schemas.publication import PublicationCreate, PublicationDetail, PublicationKind
from app.services.base import BaseService
from app.schemas.users import UserDTO


class PublicationsService(BaseService):
    HOME_PUBLICATIONS_CACHE_KEY = "cache:publications:list"
    HOME_PUBLICATIONS_CACHE_TTL_SECONDS = 300
    AVG_RATING_TTL_SECONDS = 600

    async def _ensure_avg_ratings_cached(
        self,
        publication_ids: list[int],
        mongo,
        redis,
        ttl_seconds: int,
    ) -> None:
        if not publication_ids:
            return

        keys = [f"cache:avg_rating:{pid}" for pid in publication_ids]
        cached_values = await redis.mget(keys)

        missing_ids: list[int] = []
        for pid, raw in zip(publication_ids, cached_values):
            if raw is None:
                missing_ids.append(pid)

        if not missing_ids:
            return

        # MongoDB aggregation: $group + $avg
        try:
            avg_map = await mongo.reviews.aggregate_avg_ratings(missing_ids)
        except Exception:
            avg_map = {}
        for pid in missing_ids:
            avg = avg_map.get(pid)
            await redis.set(
                f"cache:avg_rating:{pid}",
                "null" if avg is None else str(avg),
                expire=ttl_seconds,  # TTL по заданию
            )

    async def _get_home_publications_meta(
        self,
        redis,
    ) -> list[dict[str, Any]]:
        assert self.db is not None
        assert redis is not None

        cached = redis.decode_json(await redis.get(self.HOME_PUBLICATIONS_CACHE_KEY))
        if cached is not None:
            return cached

        try:
            items = await self.db.publications.get_all()
        except Exception:
            return []
        meta: list[dict[str, Any]] = []
        for item in items:
            meta.append(
                {
                    "id": item.id,
                    "title": item.title,
                    "kind": item.kind,
                    "category_name": item.category_name,
                    "editor_full_name": item.editor_full_name,
                    "published_date": item.published_date.isoformat(),
                    "views": item.views,
                }
            )

        await redis.set(
            self.HOME_PUBLICATIONS_CACHE_KEY,
            json.dumps(meta, ensure_ascii=False),
            expire=self.HOME_PUBLICATIONS_CACHE_TTL_SECONDS,
        )
        return meta

    async def get_publications(
        self,
        page: int,
        per_page: int,
        kind: PublicationKind | None,
        response: Response | None = None,
    ) -> list[dict[str, Any]]:
        """
        Возвращает страницу публикаций для главной:
        - avg_rating берётся из Redis (с подкачкой через Mongo aggregation при miss).
        """
        assert self.db is not None
        mongo = self.mongo_db
        redis = self.redis

        try:
            if self.db is None:
                return []
            if redis is None:
                base_items = await self.db.publications.get_all()
                meta = [item.model_dump() for item in base_items]
            else:
                meta = await self._get_home_publications_meta(redis)
        except Exception:
            return []
        if kind:
            meta = [m for m in meta if m["kind"] == kind]

        if response is not None:
            response.headers["X-Total-Count"] = str(len(meta))

        start = (page - 1) * per_page
        slice_meta = meta[start : start + per_page]
        ids = [int(m["id"]) for m in slice_meta]

        cached_values = [None for _ in ids]
        if mongo is not None and redis is not None:
            await self._ensure_avg_ratings_cached(
                ids,
                mongo=mongo,
                redis=redis,
                ttl_seconds=self.AVG_RATING_TTL_SECONDS,
            )
            keys = [f"cache:avg_rating:{pid}" for pid in ids]
            cached_values = await redis.mget(keys)

        out: list[dict[str, Any]] = []
        for m, raw in zip(slice_meta, cached_values):
            out.append(
                {
                    **m,
                    "avg_rating": redis.decode_number(raw) if redis is not None else None,
                    "reviews_count": 0,
                }
            )
        return out

    async def get_publication_detail(
        self,
        publication_id: int,
    ) -> PublicationDetail | dict[str, str]:
        assert self.db is not None
        mongo = self.mongo_db
        redis = self.redis

        try:
            item = await self.db.publications.get_one_or_none(id=publication_id)
        except Exception:
            return {"message": "Publications service is unavailable"}
        if item is None:
            return {"message": "Publication not found"}

        # Для демонстрации "популярности" увеличиваем просмотры.
        new_views = await self.db.publications.increment_views(id=publication_id)
        if redis is not None:
            await redis.delete(self.HOME_PUBLICATIONS_CACHE_KEY)
            await redis.set(
                f"cache:publication:views:{publication_id}",
                str(new_views),
                expire=self.HOME_PUBLICATIONS_CACHE_TTL_SECONDS,
            )

        avg = None
        if mongo is not None and redis is not None:
            await self._ensure_avg_ratings_cached(
                [publication_id],
                mongo=mongo,
                redis=redis,
                ttl_seconds=self.AVG_RATING_TTL_SECONDS,
            )
            raw = await redis.get(f"cache:avg_rating:{publication_id}")
            avg = redis.decode_number(raw)

        reviews = []
        issues = []
        reviews_available = True
        issues_available = True
        if mongo is not None:
            try:
                reviews = await mongo.reviews.list_by_publication(publication_id)
            except Exception:
                reviews = []
                reviews_available = False
            try:
                issues = await mongo.issues.list_by_publication(publication_id)
            except Exception:
                issues = []
                issues_available = False
        else:
            reviews_available = False
            issues_available = False

        if reviews:
            try:
                user_ids = list({int(r.author_id) for r in reviews if int(r.author_id) > 0})
                full_names = await self.db.users.get_full_names_map(user_ids)
                for review in reviews:
                    review.author_full_name = full_names.get(int(review.author_id))
            except Exception:
                pass

        description_html, photos = await self.db.publications.get_publication_content(publication_id)

        # Приводим DTO к форме, ожидаемой схемой PublicationDetail.
        base = item.model_dump()
        base.pop("avg_rating", None)
        base.pop("reviews_count", None)
        base["views"] = new_views
        return PublicationDetail(
            **base,
            description=description_html,
            photos=photos,
            avg_rating=avg,
            reviews_available=reviews_available,
            issues_available=issues_available,
            reviews=reviews,
            issues=issues,
        )

    async def create_publication(
        self,
        data: PublicationCreate,
        user_data: UserDTO
    ):
        assert self.db is not None

        if user_data.role != "admin":
            raise HTTPException(status_code=403, detail="Вы не имеете прав для создания статей")
        return await self.db.publications.create_with_relations(data=data, author_id=user_data.id)

    async def search_publications(
        self,
        title: str | None,
        min_rating: float | None,
        kind: PublicationKind | None,
    ) -> list[dict[str, Any]]:
        assert self.db is not None
        mongo = self.mongo_db
        redis = self.redis
        filters: dict[str, Any] = {}
        if title is not None:
            filters["title"] = title
        if kind is not None:
            filters["kind"] = kind
        candidates = await self.db.publications.get_filtered(**filters)

        ids = [c.id for c in candidates]
        cached_values = [None for _ in ids]
        if mongo is not None and redis is not None:
            await self._ensure_avg_ratings_cached(
                ids,
                mongo=mongo,
                redis=redis,
                ttl_seconds=self.AVG_RATING_TTL_SECONDS,
            )
            keys = [f"cache:avg_rating:{pid}" for pid in ids]
            cached_values = await redis.mget(keys)

        out: list[dict[str, Any]] = []
        for c, raw in zip(candidates, cached_values):
            avg = redis.decode_number(raw) if redis is not None else None
            if min_rating is not None:
                if avg is None or avg < min_rating:
                    continue
            out.append({**c.model_dump(), "avg_rating": avg})
        return out

    async def update_publication(self, publication_id: int, data: PublicationCreate, user_data: UserDTO):
        assert self.db is not None
        if user_data.role != "admin":
            raise HTTPException(status_code=403, detail="Только admin может редактировать публикации")
        updated = await self.db.publications.update_owned(
            publication_id=publication_id,
            author_id=user_data.id,
            data=data,
        )
        if updated is None:
            raise HTTPException(status_code=403, detail="Можно редактировать только свои публикации")
        return updated

    async def delete_publication(self, publication_id: int, user_data: UserDTO):
        assert self.db is not None
        if user_data.role != "admin":
            raise HTTPException(status_code=403, detail="Только admin может удалять публикации")
        deleted = await self.db.publications.delete_owned(
            publication_id=publication_id,
            author_id=user_data.id,
        )
        if not deleted:
            raise HTTPException(status_code=403, detail="Можно удалять только свои публикации")
        return {"status": "OK"}
