from fastapi import APIRouter

from app.api.v1.routes.health import router as health_router
from app.api.v1.routes.quiz import router as quiz_router
from app.api.v1.routes.report import router as report_router
from app.api.v1.routes.auth import router as auth_router
from app.api.v1.routes.history import router as history_router
from app.api.v1.routes.user import router as user_router
from app.api.v1.routes.mistakes import router as mistakes_router
from app.api.v1.routes.study import router as study_router
from app.api.v1.routes.migration import router as migration_router
from app.api.v1.routes.reports import router as reports_router


api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(quiz_router)
api_router.include_router(report_router)
api_router.include_router(auth_router)
api_router.include_router(history_router)
api_router.include_router(user_router)
api_router.include_router(mistakes_router)
api_router.include_router(study_router)
api_router.include_router(migration_router)
api_router.include_router(reports_router)
