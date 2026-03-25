from __future__ import annotations

from fastapi import APIRouter, Query

from app.api.dependencies import DBDep
from app.services.popular_service import PopularService

router = APIRouter(tags=["popular"])


@router.get("/popular")
async def popular_publications(
    db: DBDep,
    limit: int = Query(default=10, ge=1, le=50),
):
    service = PopularService(db=db)
    return await service.popular_publications(limit=limit)

