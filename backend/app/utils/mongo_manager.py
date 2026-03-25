from app.repositories.issues import IssuesRepository
from app.repositories.reviews import ReviewsRepository


class MongoManager:
    def __init__(self):
        self.reviews = ReviewsRepository()
        self.issues = IssuesRepository()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    async def is_available(self) -> bool:
        try:
            await self.reviews.model.get_pymongo_collection().database.command("ping")
            return True
        except Exception:
            return False