from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query

from app.core.csrf import verify_csrf_if_cookie_auth
from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.schemas.progress_schemas import SkillProficiencyUpdateRequest
from app.services.learning_activity_service import list_user_learning_activity
from app.services.learning_analytics_service import (
    get_course_progress_list,
    get_learning_analytics,
    get_progress_overview,
)
from app.services.skill_progress_service import (
    get_user_skill_progress,
    update_self_reported_proficiency,
)

router = APIRouter(prefix="/progress", tags=["Learning Progress & Analytics"])


@router.get("/overview", response_model=APIResponse)
async def progress_overview_endpoint(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await get_progress_overview(current_user)
    return APIResponse(success=True, message="Progress overview retrieved.", data=data)


@router.get("/activity", response_model=APIResponse)
async def progress_activity_endpoint(
    limit: int = Query(default=100, ge=1, le=500),
    activity_type: Optional[str] = Query(default=None),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await list_user_learning_activity(current_user, limit=limit, activity_type=activity_type)
    return APIResponse(success=True, message="Learning activity retrieved.", data=data)


@router.get("/courses", response_model=APIResponse)
async def progress_courses_endpoint(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await get_course_progress_list(current_user)
    return APIResponse(success=True, message="Course progress retrieved.", data=data)


@router.get("/skills", response_model=APIResponse)
async def progress_skills_endpoint(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await get_user_skill_progress(current_user)
    return APIResponse(success=True, message="Skill progress retrieved.", data=data)


@router.put("/skills", response_model=APIResponse, dependencies=[Depends(verify_csrf_if_cookie_auth)])
async def update_skill_proficiency_endpoint(
    payload: SkillProficiencyUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await update_self_reported_proficiency(current_user, payload)
    return APIResponse(success=True, message="Self-reported skill proficiency updated.", data=data)


@router.get("/analytics", response_model=APIResponse)
async def progress_analytics_endpoint(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await get_learning_analytics(current_user)
    return APIResponse(success=True, message="Learning analytics retrieved.", data=data)
