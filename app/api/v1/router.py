from fastapi import APIRouter
from app.api.v1.dataset import router as dataset_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.ml import router as ml_router
from app.api.v1.action_center import router as action_center_router
from app.api.v1.reports import router as reports_router
from app.api.v1.status import router as status_router

api_router = APIRouter()

api_router.include_router(status_router)
api_router.include_router(dataset_router)
api_router.include_router(analytics_router)
api_router.include_router(ml_router)
api_router.include_router(action_center_router)
api_router.include_router(reports_router)
