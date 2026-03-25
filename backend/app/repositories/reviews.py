from __future__ import annotations

from datetime import datetime
from beanie import PydanticObjectId

from app.models.review import Review
from app.schemas.review import ReviewCreate, ReviewRead, ReviewUpdate

from app.repositories.base_mdb import MongoBaseRepository


class ReviewsRepository(MongoBaseRepository):
    model = Review
    
    @staticmethod
    def _to_read(entity: Review) -> ReviewRead:
        data = entity.model_dump()
        data["id"] = str(entity.id)
        return ReviewRead.model_validate(data)

    async def add_review(self, data: ReviewCreate) -> ReviewRead:
        entity = Review(
            publication_id=data.publication_id,
            author_id=data.author_id,
            text=data.text,
            rating=data.rating,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        await entity.insert()
        return self._to_read(entity)

    async def list_by_publication(self, publication_id: int, limit: int = 50) -> list[ReviewRead]:
        collection = Review.get_pymongo_collection()
        rows = await (
            collection.find({"publication_id": publication_id})
            .sort("created_at", -1)
            .limit(limit)
            .to_list(length=limit)
        )
        result: list[ReviewRead] = []
        for row in rows:
            try:
                author_id = row.get("author_id")
                if author_id is None:
                    author_id = 0
                result.append(
                    ReviewRead(
                        id=str(row.get("_id")),
                        publication_id=int(row.get("publication_id")),
                        author_id=int(author_id),
                        author_full_name=None,
                        text=str(row.get("text", "")),
                        rating=int(row.get("rating", 0)),
                        created_at=row.get("created_at"),
                        updated_at=row.get("updated_at"),
                    )
                )
            except Exception:
                continue
        return result

    async def update_owned(self, review_id: str, author_id: int, data: ReviewUpdate) -> ReviewRead | None:
        entity = await Review.get(PydanticObjectId(review_id))
        if entity is None or int(entity.author_id) != int(author_id):
            return None
        if data.text is not None:
            entity.text = data.text
        if data.rating is not None:
            entity.rating = data.rating
        entity.updated_at = data.updated_at
        await entity.save()
        return self._to_read(entity)

    async def delete_owned(self, review_id: str, author_id: int) -> int | None:
        entity = await Review.get(PydanticObjectId(review_id))
        if entity is None or int(entity.author_id) != int(author_id):
            return None
        publication_id = int(entity.publication_id)
        await entity.delete()
        return publication_id

    async def aggregate_avg_ratings(self, publication_ids: list[int]) -> dict[int, float]:
        if not publication_ids:
            return {}

        pipeline = [
            {"$match": {"publication_id": {"$in": publication_ids}}},
            {"$group": {"_id": "$publication_id", "avg_rating": {"$avg": "$rating"}}},
            {"$project": {"_id": 0, "publication_id": "$_id", "avg_rating": 1}},
        ]

        # NOTE: в вашей версии beanie/motor вызов `Review.aggregate(...).to_list()`
        # приводит к ошибке совместимости (AsyncIOMotorLatentCommandCursor не await).
        # Поэтому делаем агрегирование напрямую через мотор-коллекцию.
        collection = Review.get_pymongo_collection()
        cursor = collection.aggregate(pipeline)
        rows = await cursor.to_list(length=len(publication_ids))
        result: dict[int, float] = {}
        for row in rows:
            publication_id = int(row["publication_id"])
            avg_rating = row.get("avg_rating")
            if avg_rating is None:
                continue
            result[publication_id] = float(avg_rating)
        return result

