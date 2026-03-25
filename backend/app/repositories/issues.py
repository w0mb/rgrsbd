from __future__ import annotations

from datetime import datetime

from beanie import PydanticObjectId

from app.models.issue import Issue
from app.schemas.issue import IssueCreate, IssueRead
from app.repositories.base_mdb import MongoBaseRepository


class IssuesRepository(MongoBaseRepository):
    model = Issue

    async def list_by_publication(self, publication_id: int, limit: int = 20) -> list[IssueRead]:
        collection = Issue.get_pymongo_collection()
        rows = await (
            collection.find({"publication_id": publication_id})
            .sort("issue_date", -1)
            .limit(limit)
            .to_list(length=limit)
        )
        result: list[IssueRead] = []
        for row in rows:
            try:
                result.append(
                    IssueRead(
                        id=str(row["_id"]),
                        publication_id=int(row["publication_id"]),
                        issue_title=str(row.get("issue_title", "")),
                        issue_date=row["issue_date"],
                        volume=row.get("volume"),
                        created_at=row.get("created_at"),
                    )
                )
            except Exception:
                continue
        return result

    async def create_issue(self, data: IssueCreate) -> IssueRead:
        entity = Issue(
            publication_id=data.publication_id,
            issue_title=data.issue_title,
            issue_date=data.issue_date,
            volume=data.volume,
            created_at=datetime.utcnow(),
        )
        await entity.insert()
        return IssueRead(
            id=str(entity.id),
            publication_id=entity.publication_id,
            issue_title=entity.issue_title,
            issue_date=entity.issue_date,
            volume=entity.volume,
            created_at=entity.created_at,
        )

    async def get_by_id(self, issue_id: str) -> Issue | None:
        try:
            return await Issue.get(PydanticObjectId(issue_id))
        except Exception:
            return None

    async def delete_by_id(self, issue_id: str) -> bool:
        entity = await self.get_by_id(issue_id)
        if entity is None:
            return False
        await entity.delete()
        return True

