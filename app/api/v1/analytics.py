from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.services.data_loader import DatasetManager
from app.core.exceptions import DatasetNotReadyException
from app.schemas.analytics import DashboardSnapshot
from app.schemas.customer_analytics import CustomerAnalyticsSnapshot, CustomerHistoryPoint

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/dashboard", response_model=DashboardSnapshot)
def get_dashboard_analytics(
    startDate: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    endDate: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    country: Optional[str] = Query("All Countries", description="Country filter"),
    interval: str = Query("month", description="Time trend interval (day/week/month)")
):
    """
    SRS FR-006, FR-007, FR-008:
    Returns sales dashboard aggregates, time trends, top product rankings,
    and country distribution within the active filter context.
    """
    if not DatasetManager.is_ready():
        raise DatasetNotReadyException()
        
    return DatasetManager.get_dashboard_data(
        start_date=startDate,
        end_date=endDate,
        country=country,
        interval=interval
    )

@router.get(
    "/customers",
    response_model=CustomerAnalyticsSnapshot,
    response_model_exclude_unset=True
)
def get_customer_analytics():
    """
    SRS FR-009:
    Returns RFM profile analytics for eligible customers,
    frequency/recency/monetary distributions, and observation date.
    """
    if not DatasetManager.is_ready():
        raise DatasetNotReadyException()
        
    return DatasetManager.get_customer_analytics_data()

@router.get("/customers/{customer_id}/history", response_model=List[CustomerHistoryPoint])
def get_customer_transaction_history(customer_id: str):
    """Return monthly sales and invoice counts for a customer's detail view."""
    if not DatasetManager.is_ready():
        raise DatasetNotReadyException()

    history = DatasetManager.get_customer_history(customer_id)
    if history is None:
        raise HTTPException(status_code=404, detail=f"Customer '{customer_id}' was not found.")
    return history

@router.get("/countries")
def get_country_options():
    """List of available countries in the dataset."""
    if not DatasetManager.is_ready():
        raise DatasetNotReadyException()
    return {"countries": DatasetManager.get_countries()}
