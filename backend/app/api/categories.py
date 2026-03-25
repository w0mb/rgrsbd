from __future__ import annotations

from fastapi import APIRouter, Query

from app.api.dependencies import DBDep
from app.services.categories_service import CategoriesService

router = APIRouter(tags=["categories"])


@router.get("/categories")
async def list_categories(
    db: DBDep,
    limit: int = Query(default=50, ge=1, le=500),
):
    """
    Рубрики (категории) и сколько публикаций в каждой.
    """
    service = CategoriesService(db=db)
    return await service.list_categories(limit=limit)

