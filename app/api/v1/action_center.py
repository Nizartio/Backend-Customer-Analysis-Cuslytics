from typing import Optional
from fastapi import APIRouter, Query
from app.services.data_loader import DatasetManager
from app.services.experiment_store import ExperimentStore
from app.core.exceptions import DatasetNotReadyException
from app.schemas.action_center import ActionCenterSnapshot
from app.ml_engine.segmentation import execute_kmeans_pipeline

router = APIRouter(prefix="/action-center", tags=["Action Center"])

@router.get("", response_model=ActionCenterSnapshot)
@router.get("/", response_model=ActionCenterSnapshot)
def get_action_center_snapshot(
    experimentId: Optional[str] = Query(None, description="Specific Experiment ID (optional)")
):
    """
    SRS Section 7 & FR-015:
    Returns transparent, rule-based tactical business recommendations
    derived from observed cluster profiles with supporting evidence and limitations.
    """
    if not DatasetManager.is_ready():
        raise DatasetNotReadyException()
        
    date_range = DatasetManager.get_date_range()
    target_id = experimentId or ExperimentStore.get_latest_experiment_id()
    
    recommendations = None
    if target_id:
        recommendations = ExperimentStore.get_recommendations(target_id)
        
    # If no saved recommendations exist yet, train baseline pipeline and persist
    if not recommendations:
        rfm = DatasetManager.get_rfm_data()
        res = execute_kmeans_pipeline(rfm, k=4, random_seed=42, date_range=date_range)
        recommendations = res["recommendations"]
        
    return {
        "dataStatus": "available",
        "analysisPeriod": date_range,
        "sourceLabel": "UCI Online Retail II",
        "recommendations": recommendations
    }
