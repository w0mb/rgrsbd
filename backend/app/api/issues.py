from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.api.dependencies import DBDep, MongoDep, UserIdDep
from app.schemas.issue import IssueCreate, IssueRead
from app.services.auth import AuthService
from app.services.issues_service import IssuesService

router = APIRouter(tags=["issues"])


@router.get("/issues", response_model=list[IssueRead])
async def list_issues(
    mongo: MongoDep,
    publication_id: int = Query(..., ge=1),
):
    service = IssuesService(mongo_db=mongo)
    return await service.list_issues(publication_id)


@router.post("/issues", response_model=IssueRead)
async def create_issue(
    data: IssueCreate,
    user_id: UserIdDep,
    mongo: MongoDep,
    db: DBDep,
):
    user_data = await AuthService(db).get_one_or_none_user(user_id)
    if user_data is None:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    service = IssuesService(db=db, mongo_db=mongo)
    return await service.create_issue(data, user_data)


@router.delete("/issues/{issue_id}")
async def delete_issue(
    issue_id: str,
    user_id: UserIdDep,
    mongo: MongoDep,
    db: DBDep,
):
    user_data = await AuthService(db).get_one_or_none_user(user_id)
    if user_data is None:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    service = IssuesService(db=db, mongo_db=mongo)
    await service.delete_issue(issue_id, user_data)
    return {"status": "OK"}
