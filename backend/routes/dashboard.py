"""Dashboard aggregation routes."""

from fastapi import APIRouter, Query, HTTPException, Depends
from datetime import datetime
from typing import List
from backend.models import HourlyAggregateResponse
from backend.services import DashboardService

router = APIRouter(prefix="/aggregates", tags=["dashboard"])


def get_dashboard_service():
    """Dependency injection for DashboardService."""
    return DashboardService()


@router.get("/hourly", response_model=List[HourlyAggregateResponse])
async def get_hourly_aggregates(
    start_date: str = Query(..., description="Start date in YYYY-MM-DD format", regex=r"^\d{4}-\d{2}-\d{2}$"),
    end_date: str = Query(..., description="End date in YYYY-MM-DD format", regex=r"^\d{4}-\d{2}-\d{2}$"),
    service: DashboardService = Depends(get_dashboard_service)
):
    """
    Get hourly aggregated data for staff availability vs Jira tickets.
    
    Ensures every hour in the range is represented with load factor calculation.
    """
    try:
        # Validate date format
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")
        
        data = service.get_hourly_aggregates(start_date, end_date)
        return [HourlyAggregateResponse(**record) for record in data]
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/hourly-today", response_model=List[HourlyAggregateResponse])
async def get_today_hourly_aggregates(service: DashboardService = Depends(get_dashboard_service)):
    """
    Get hourly aggregated data for today.
    
    Returns list of hourly aggregates for the current date.
    """
    try:
        data = service.get_hourly_aggregates_today()
        return [HourlyAggregateResponse(**record) for record in data]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
