from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Response
from fastapi.responses import JSONResponse

from app.api.dependencies import DBDep, MongoDep, PaginationDep, RedisDep, UserIdDep
from app.schemas.publication import PublicationCreate, PublicationKind
from app.services.publications_service import PublicationsService
from app.services.auth import AuthService

router = APIRouter(tags=["publications"])

@router.get("/publications/search")
async def search_publications(
    db: DBDep,
    mongo: MongoDep,
    redis: RedisDep,
    title: str | None = Query(default=None),
    min_rating: float | None = Query(default=None, ge=1, le=5),
    kind: PublicationKind | None = Query(default=None),
):
    service = PublicationsService(db=db, mongo_db=mongo, redis=redis)
    return await service.search_publications(
        title=title,
        min_rating=min_rating,
        kind=kind,
    )

@router.get("/publications")
async def list_publications(
    pagination: PaginationDep,
    response: Response,
    db: DBDep,
    mongo: MongoDep,
    redis: RedisDep,
    kind: PublicationKind | None = Query(default=None),
):
    service = PublicationsService(db=db, mongo_db=mongo, redis=redis)
    page = pagination.page or 1
    per_page = pagination.per_page or 6
    return await service.get_publications(
        page=page,
        per_page=per_page,
        kind=kind,
        response=response,
    )


@router.get("/publications/{publication_id}")
async def get_publication_detail(
    publication_id: int,
    db: DBDep,
    mongo: MongoDep,
    redis: RedisDep,
):
    service = PublicationsService(db=db, mongo_db=mongo, redis=redis)
    res = await service.get_publication_detail(publication_id=publication_id)
    if isinstance(res, dict) and res.get("message") == "Publication not found":
        return JSONResponse(res, status_code=404)
    return res


@router.post("/publications")
async def create_publication(
    data: PublicationCreate,
    db: DBDep,
    user_id: UserIdDep
):
    user_data = await AuthService(db).get_one_or_none_user(user_id)
    if user_data is None:
        raise HTTPException(status_code=401, detail="Не удалось найти пользователя, зарегестрируйтесь или залогиньтесь")
    service = PublicationsService(db=db)
    res = await service.create_publication(data=data, user_data=user_data)
    await db.commit()
    return res


@router.put("/publications/{publication_id}")
async def edit_publication(
    publication_id: int,
    data: PublicationCreate,
    db: DBDep,
    user_id: UserIdDep,
):
    user_data = await AuthService(db).get_one_or_none_user(user_id)
    if user_data is None:
        raise HTTPException(status_code=401, detail="Не удалось найти пользователя, зарегестрируйтесь или залогиньтесь")
    service = PublicationsService(db=db)
    res = await service.update_publication(publication_id=publication_id, data=data, user_data=user_data)
    await db.commit()
    return res


@router.delete("/publications/{publication_id}")
async def remove_publication(
    publication_id: int,
    db: DBDep,
    user_id: UserIdDep,
):
    user_data = await AuthService(db).get_one_or_none_user(user_id)
    if user_data is None:
        raise HTTPException(status_code=401, detail="Не удалось найти пользователя, зарегестрируйтесь или залогиньтесь")
    service = PublicationsService(db=db)
    res = await service.delete_publication(publication_id=publication_id, user_data=user_data)
    await db.commit()
    return res




