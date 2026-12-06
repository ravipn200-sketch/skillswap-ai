from typing import List, Optional
from fastapi import APIRouter, Depends, Query, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.csrf import verify_csrf_if_cookie_auth
from app.core.rate_limiter import custom_skill_rate_limiter
from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.schemas.profile import ProfileOut
from app.schemas.skill import (
    AddToLearningRequest,
    AddToTeachingRequest,
    CustomSkillCreateRequest,
    SkillCategoryOut,
    SkillListOut,
    SkillOut,
)
from app.services.auth_service import validate_token_and_get_user
from app.services.skill_service import (
    add_skill_to_learning_goals,
    add_skill_to_teaching_skills,
    create_custom_skill,
    get_categories_with_counts,
    get_related_skills,
    get_saved_skills,
    get_skill_by_id,
    list_or_search_skills,
    remove_saved_skill_for_user,
    save_skill_for_user,
)
from app.utils.responses import success_response
from app.core.config import get_settings

router = APIRouter(prefix="/skills", tags=["Universal Skill Discovery"])
optional_bearer = HTTPBearer(auto_error=False)


async def get_optional_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_bearer),
) -> Optional[dict]:
    """Resolve authenticated user if present, otherwise return None for public endpoints."""
    settings = get_settings()
    token = (
        credentials.credentials
        if credentials and credentials.credentials
        else request.cookies.get(settings.AUTH_COOKIE_NAME)
    )
    if not token:
        return None
    try:
        res = await validate_token_and_get_user(token)
        return res["user"]
    except Exception:
        return None


@router.get("", response_model=APIResponse[SkillListOut])
async def list_skills(
    category: Optional[str] = None,
    difficulty_level: Optional[str] = None,
    proficiency_level: Optional[str] = None,
    is_verified: Optional[bool] = None,
    is_custom: Optional[bool] = None,
    sort: str = Query(default="relevance", pattern="^(relevance|newest|popularity)$"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=12, ge=1, le=50),
    current_user: Optional[dict] = Depends(get_optional_user),
):
    """List paginated skills from the universal catalog."""
    data = await list_or_search_skills(
        category=category,
        difficulty_level=difficulty_level,
        proficiency_level=proficiency_level,
        is_verified=is_verified,
        is_custom=is_custom,
        sort=sort,
        page=page,
        limit=limit,
        user_id=current_user["id"] if current_user else None,
    )
    return success_response(data=data, message="Skills fetched successfully")


@router.get("/categories", response_model=APIResponse[List[SkillCategoryOut]])
async def list_categories():
    """Return all 12 universal skill categories with live catalog counts."""
    data = await get_categories_with_counts()
    return success_response(data=data, message="Skill categories fetched")


@router.get("/search", response_model=APIResponse[SkillListOut])
async def search_skills(
    q: str = Query(default="", max_length=120),
    category: Optional[str] = None,
    difficulty_level: Optional[str] = None,
    proficiency_level: Optional[str] = None,
    is_verified: Optional[bool] = None,
    is_custom: Optional[bool] = None,
    sort: str = Query(default="relevance", pattern="^(relevance|newest|popularity)$"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=12, ge=1, le=50),
    current_user: Optional[dict] = Depends(get_optional_user),
):
    """Search skills across name, description, tags, category, and subcategory."""
    data = await list_or_search_skills(
        q=q,
        category=category,
        difficulty_level=difficulty_level,
        proficiency_level=proficiency_level,
        is_verified=is_verified,
        is_custom=is_custom,
        sort=sort,
        page=page,
        limit=limit,
        user_id=current_user["id"] if current_user else None,
    )
    return success_response(data=data, message="Skill search completed")


@router.get("/saved", response_model=APIResponse[List[SkillOut]])
async def read_saved_skills(current_user: dict = Depends(get_current_user)):
    """Return all skills saved by the authenticated user."""
    data = await get_saved_skills(current_user)
    return success_response(data=data, message="Saved skills fetched")


@router.post(
    "/custom",
    response_model=APIResponse[SkillOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth), Depends(custom_skill_rate_limiter)],
)
async def submit_custom_skill(
    payload: CustomSkillCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Submit a new custom skill to the catalog with pending_review moderation status."""
    data = await create_custom_skill(payload, current_user)
    return success_response(data=data, message="Custom skill added to catalog")


@router.get("/{skill_id}", response_model=APIResponse[SkillOut])
async def read_skill_details(
    skill_id: str,
    current_user: Optional[dict] = Depends(get_optional_user),
):
    """Fetch full details for a single catalog skill."""
    data = await get_skill_by_id(
        skill_id,
        user_id=current_user["id"] if current_user else None,
    )
    return success_response(data=data, message="Skill details fetched")


@router.get("/{skill_id}/related", response_model=APIResponse[List[SkillOut]])
async def read_related_skills(
    skill_id: str,
    limit: int = Query(default=4, ge=1, le=12),
    current_user: Optional[dict] = Depends(get_optional_user),
):
    """Fetch related skills in the same category or with overlapping tags."""
    data = await get_related_skills(
        skill_id,
        limit=limit,
        user_id=current_user["id"] if current_user else None,
    )
    return success_response(data=data, message="Related skills fetched")


@router.post(
    "/{skill_id}/save",
    response_model=APIResponse[SkillOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def save_skill(
    skill_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Save a skill to the authenticated user's saved list."""
    data = await save_skill_for_user(skill_id, current_user)
    return success_response(data=data, message="Skill saved")


@router.delete(
    "/{skill_id}/save",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def unsave_skill(
    skill_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Remove a skill from the authenticated user's saved list."""
    await remove_saved_skill_for_user(skill_id, current_user)
    return success_response(data=None, message="Skill removed from saved list")


@router.post(
    "/{skill_id}/add-to-learning",
    response_model=APIResponse[ProfileOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def add_to_learning(
    skill_id: str,
    payload: AddToLearningRequest,
    current_user: dict = Depends(get_current_user),
):
    """Add a catalog skill to the authenticated user's learning goals."""
    data = await add_skill_to_learning_goals(skill_id, payload, current_user)
    return success_response(data=data, message="Skill added to learning goals")


@router.post(
    "/{skill_id}/add-to-teaching",
    response_model=APIResponse[ProfileOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def add_to_teaching(
    skill_id: str,
    payload: AddToTeachingRequest,
    current_user: dict = Depends(get_current_user),
):
    """Add a catalog skill to the authenticated user's teaching skills."""
    data = await add_skill_to_teaching_skills(skill_id, payload, current_user)
    return success_response(data=data, message="Skill added to teaching skills")
