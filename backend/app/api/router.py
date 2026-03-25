from fastapi import APIRouter

from app.api.auth import router as auth_router
from app.api.categories import router as categories_router
from app.api.health import router as health_router
from app.api.issues import router as issues_router
from app.api.publications import router as publications_router
from app.api.popular import router as popular_router
from app.api.reviews import router as reviews_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(health_router)
api_router.include_router(publications_router)
api_router.include_router(reviews_router)
api_router.include_router(issues_router)
api_router.include_router(categories_router)
api_router.include_router(popular_router)
