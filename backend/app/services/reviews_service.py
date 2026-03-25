from __future__ import annotations

from datetime import datetime

from fastapi import HTTPException

from app.schemas.review import ReviewCreate, ReviewRead
from app.services.base import BaseService
from app.schemas.users import UserDTO
from app.schemas.review import ReviewUpdate


class ReviewsService(BaseService):
    AVG_RATING_TTL_SECONDS = 600

    async def _sync_avg_rating_cache(self, publication_id: int) -> None:
        if self.redis is None or self.mongo_db is None:
            return
        try:
            avg_map = await self.mongo_db.reviews.aggregate_avg_ratings([publication_id])
            avg = avg_map.get(publication_id)
            await self.redis.set(
                f"cache:avg_rating:{publication_id}",
                "null" if avg is None else str(avg),
                expire=self.AVG_RATING_TTL_SECONDS,
            )
        except Exception:
            pass

    async def create_review(self, data: ReviewCreate, user_data: UserDTO) -> dict:
        if self.mongo_db is None:
            return {"ok": False, "reason": "reviews storage unavailable"}
        payload = ReviewCreate(
            author_id=user_data.id,
            publication_id=data.publication_id,
            text=data.text,
            rating=data.rating,
        )
        try:
            await self.mongo_db.reviews.add_review(payload)
        except Exception:
            return {"ok": False, "reason": "reviews storage unavailable"}

        await self._sync_avg_rating_cache(payload.publication_id)
        return {"ok": True}

    async def list_reviews(self, publication_id: int) -> list[ReviewRead]:
        if self.mongo_db is None:
            return []
        try:
            return await self.mongo_db.reviews.list_by_publication(publication_id)
        except Exception:
            return []

    async def update_review(self, review_id: str, user_id: int, text: str | None, rating: int | None):
        if self.mongo_db is None:
            raise HTTPException(status_code=503, detail="Хранилище отзывов недоступно")
        if text is None and rating is None:
            raise HTTPException(status_code=400, detail="Нечего обновлять")
        updated = await self.mongo_db.reviews.update_owned(
            review_id=review_id,
            author_id=user_id,
            data=ReviewUpdate(
                text=text,
                rating=rating,
                updated_at=datetime.utcnow(),
            ),
        )
        if updated is None:
            raise HTTPException(status_code=403, detail="Нет прав на редактирование отзыва")
        await self._sync_avg_rating_cache(updated.publication_id)
        return updated

    async def delete_review(self, review_id: str, user_id: int):
        if self.mongo_db is None:
            raise HTTPException(status_code=503, detail="Хранилище отзывов недоступно")
        publication_id = await self.mongo_db.reviews.delete_owned(review_id=review_id, author_id=user_id)
        if publication_id is None:
            raise HTTPException(status_code=403, detail="Нет прав на удаление отзыва")
        await self._sync_avg_rating_cache(publication_id)
        return {"status": "OK"}

