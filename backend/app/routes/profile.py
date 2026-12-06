from fastapi import APIRouter, Depends

from app.core.csrf import verify_csrf_if_cookie_auth
from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.schemas.profile import OnboardingStatusOut, ProfileOut, ProfileUpdateRequest
from app.services.profile_service import (
    get_onboarding_status,
    get_or_create_profile,
    update_profile,
)
from app.utils.responses import success_response

router = APIRouter(prefix="/profile", tags=["Profile & Onboarding"])


@router.get("", response_model=APIResponse[ProfileOut])
async def read_profile(current_user: dict = Depends(get_current_user)):
    """Fetch the authenticated user's profile and onboarding progress."""
    profile = await get_or_create_profile(current_user)
    return success_response(data=profile, message="Profile fetched successfully")


@router.put(
    "",
    response_model=APIResponse[ProfileOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def save_profile(
    payload: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Save profile updates or partial onboarding step progress."""
    profile = await update_profile(current_user, payload, mark_completed=False)
    return success_response(data=profile, message="Profile progress saved")


@router.put(
    "/onboarding",
    response_model=APIResponse[ProfileOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def submit_onboarding(
    payload: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Validate and finalize the 7-step student onboarding."""
    profile = await update_profile(current_user, payload, mark_completed=True)
    return success_response(data=profile, message="Onboarding completed successfully")


@router.get("/onboarding-status", response_model=APIResponse[OnboardingStatusOut])
async def read_onboarding_status(current_user: dict = Depends(get_current_user)):
    """Return whether the authenticated user has completed onboarding."""
    status_data = await get_onboarding_status(current_user)
    return success_response(data=status_data, message="Onboarding status fetched")
