from __future__ import annotations

from fastapi import HTTPException

from app.schemas.issue import IssueCreate, IssueRead
from app.schemas.users import UserDTO
from app.services.base import BaseService


class IssuesService(BaseService):
    async def list_issues(self, publication_id: int) -> list[IssueRead]:
        if self.mongo_db is None:
            return []
        try:
            return await self.mongo_db.issues.list_by_publication(publication_id)
        except Exception:
            return []

    async def create_issue(self, data: IssueCreate, user_data: UserDTO) -> IssueRead:
        if self.mongo_db is None:
            raise HTTPException(status_code=503, detail="Номера выпусков недоступны")
        if self.db is None:
            raise HTTPException(status_code=503, detail="База публикаций недоступна")
        if user_data.role != "admin":
            raise HTTPException(status_code=403, detail="Только admin может добавлять выпуски")
        pub = await self.db.publications.get_one_or_none(id=data.publication_id)
        if pub is None:
            raise HTTPException(status_code=404, detail="Публикация не найдена")
        if int(pub.author_id or 0) != int(user_data.id):
            raise HTTPException(status_code=403, detail="Можно добавлять выпуски только к своим публикациям")
        try:
            return await self.mongo_db.issues.create_issue(data)
        except Exception:
            raise HTTPException(status_code=503, detail="Не удалось сохранить выпуск")

    async def delete_issue(self, issue_id: str, user_data: UserDTO) -> None:
        if self.mongo_db is None:
            raise HTTPException(status_code=503, detail="Номера выпусков недоступны")
        if self.db is None:
            raise HTTPException(status_code=503, detail="База публикаций недоступна")
        if user_data.role != "admin":
            raise HTTPException(status_code=403, detail="Только admin может удалять выпуски")
        issue = await self.mongo_db.issues.get_by_id(issue_id)
        if issue is None:
            raise HTTPException(status_code=404, detail="Выпуск не найден")
        pub = await self.db.publications.get_one_or_none(id=issue.publication_id)
        if pub is None:
            raise HTTPException(status_code=404, detail="Публикация не найдена")
        if int(pub.author_id or 0) != int(user_data.id):
            raise HTTPException(status_code=403, detail="Можно удалять выпуски только у своих публикаций")
        deleted = await self.mongo_db.issues.delete_by_id(issue_id)
        if not deleted:
            raise HTTPException(status_code=400, detail="Не удалось удалить выпуск")
