
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
from app.models.issue import Issue
from app.models.review import Review

class Database:
    client: AsyncIOMotorClient = None

db = Database()

async def get_database() -> AsyncIOMotorClient:
    return db.client

async def connect():
    db.client = AsyncIOMotorClient(str(settings.MONGO_URL), serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
    await init_beanie(
        database=db.client[settings.MONGO_DB_NAME],
        document_models=[Review, Issue],
    )
async def close():

    db.client.close()
