from fastapi import APIRouter

from app.api.dependencies import DBDep, MongoDep, RedisDep

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(
    db: DBDep,
    mongo: MongoDep,
    redis: RedisDep,
):
    postgres_ok = await db.is_available()
    mongo_ok = await mongo.is_available()
    redis_ok = await redis.is_available()
    return {
        "status": "ok",
        "dependencies": {
            "postgres": postgres_ok,
            "mongodb": mongo_ok,
            "redis": redis_ok,
        },
    }
