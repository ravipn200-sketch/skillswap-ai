from fastapi import APIRouter, Depends

from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.schemas.dashboard import (
    DashboardActivityOut,
    DashboardOverviewOut,
    DashboardRecommendationsOut,
)
from app.services.dashboard_service import (
    get_dashboard_activity,
    get_dashboard_overview,
    get_dashboard_recommendations,
)
from app.utils.responses import success_response

router = APIRouter(prefix="/dashboard", tags=["Student Dashboard"])


@router.get("/overview", response_model=APIResponse[DashboardOverviewOut])
async def read_dashboard_overview(current_user: dict = Depends(get_current_user)):
    """Return authenticated student's dashboard metrics, skills, roadmap, sessions, and notifications."""
    data = await get_dashboard_overview(current_user)
    return success_response(data=data, message="Dashboard overview fetched")


@router.get("/activity", response_model=APIResponse[DashboardActivityOut])
async def read_dashboard_activity(current_user: dict = Depends(get_current_user)):
    """Return authenticated student's weekly learning activity data."""
    data = await get_dashboard_activity(current_user)
    return success_response(data=data, message="Dashboard activity fetched")


@router.get("/recommendations", response_model=APIResponse[DashboardRecommendationsOut])
async def read_dashboard_recommendations(current_user: dict = Depends(get_current_user)):
    """Return course recommendations tailored to the authenticated student's profile."""
    data = await get_dashboard_recommendations(current_user)
    return success_response(data=data, message="Dashboard recommendations fetched")
