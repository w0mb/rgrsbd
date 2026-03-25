from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.api.dependencies import DBDep, MongoDep, RedisDep, UserIdDep
from app.schemas.review import ReviewCreate, ReviewRead
from app.services.reviews_service import ReviewsService
from app.services.auth import AuthService

router = APIRouter(tags=["reviews"])


@router.post("/reviews")
async def create_review(
    data: ReviewCreate,
    user_id: UserIdDep,
    mongo: MongoDep,
    redis: RedisDep,
    db: DBDep
):
    user_data = await AuthService(db).get_one_or_none_user(user_id)
    if user_data is None:
        raise HTTPException(status_code=401, detail="Не удалось найти пользователя, зарегестрируйтесь или залогиньтесь")
    service = ReviewsService(mongo_db=mongo, redis=redis)
    return await service.create_review(data, user_data)


@router.get("/reviews")
async def list_reviews(
    mongo: MongoDep,
    publication_id: int = Query(..., ge=1),
):
    service = ReviewsService(mongo_db=mongo)
    return await service.list_reviews(publication_id=publication_id)


class ReviewUpdateRequest(BaseModel):
    text: str | None = None
    rating: int | None = None


@router.put("/reviews/{review_id}")
async def update_review(
    review_id: str,
    payload: ReviewUpdateRequest,
    user_id: UserIdDep,
    mongo: MongoDep,
    redis: RedisDep,
):
    service = ReviewsService(mongo_db=mongo, redis=redis)
    return await service.update_review(
        review_id=review_id,
        user_id=user_id,
        text=payload.text,
        rating=payload.rating,
    )


@router.delete("/reviews/{review_id}")
async def delete_review(
    review_id: str,
    user_id: UserIdDep,
    mongo: MongoDep,
    redis: RedisDep,
):
    service = ReviewsService(mongo_db=mongo, redis=redis)
    return await service.delete_review(review_id=review_id, user_id=user_id)

