from typing import Any, Dict
from fastapi import APIRouter, Depends

from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.services.achievement_service import (
    evaluate_and_get_achievements,
    list_public_achievement_catalog,
)

router = APIRouter(prefix="/achievements", tags=["Achievements & Badges"])


@router.get("", response_model=APIResponse)
async def list_achievements_catalog_endpoint():
    data = await list_public_achievement_catalog()
    return APIResponse(success=True, message="Achievements catalog retrieved.", data=data)


@router.get("/mine", response_model=APIResponse)
async def my_achievements_endpoint(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await evaluate_and_get_achievements(current_user)
    return APIResponse(success=True, message="User achievements retrieved.", data=data)
