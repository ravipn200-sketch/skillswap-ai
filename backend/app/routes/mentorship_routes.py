from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, status

from app.core.csrf import verify_csrf_if_cookie_auth
from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.schemas.community_schemas import (
    LearningSessionCreateRequest,
    LearningSessionUpdateRequest,
    MentorProfileUpdate,
    MentorshipRequestCreate,
    MentorshipRespondRequest,
)
from app.services.mentorship_service import (
    create_learning_session,
    create_mentorship_request,
    get_learning_session,
    get_or_create_mentor_profile,
    list_learning_sessions,
    list_mentors,
    list_mentorship_relationships,
    list_mentorship_requests,
    respond_mentorship_request,
    update_mentor_profile,
    update_or_cancel_learning_session,
)
from app.utils.responses import success_response

router = APIRouter(tags=["Mentorship & Learning Sessions"])


@router.get("/mentorship/mentors", response_model=APIResponse[List[Dict[str, Any]]])
async def discover_mentors(
    skill: Optional[str] = None,
    language: Optional[str] = None,
    day: Optional[str] = None,
):
    data = await list_mentors(skill=skill, language=language, day=day)
    return success_response(data=data, message="Mentors fetched")


@router.get("/mentorship/profile", response_model=APIResponse[Dict[str, Any]])
async def read_my_mentor_profile(current_user: dict = Depends(get_current_user)):
    data = await get_or_create_mentor_profile(current_user)
    return success_response(data=data, message="Mentor profile fetched")


@router.put(
    "/mentorship/profile",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def save_my_mentor_profile(
    payload: MentorProfileUpdate,
    current_user: dict = Depends(get_current_user),
):
    data = await update_mentor_profile(payload, current_user)
    return success_response(data=data, message="Mentor profile updated")


@router.post(
    "/mentorship/requests",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def send_mentorship_request(
    payload: MentorshipRequestCreate,
    current_user: dict = Depends(get_current_user),
):
    data = await create_mentorship_request(payload, current_user)
    return success_response(data=data, message="Mentorship request sent")


@router.get("/mentorship/requests", response_model=APIResponse[List[Dict[str, Any]]])
async def read_mentorship_requests(current_user: dict = Depends(get_current_user)):
    data = await list_mentorship_requests(current_user)
    return success_response(data=data, message="Mentorship requests fetched")


@router.post(
    "/mentorship/requests/{request_id}/respond",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def respond_to_mentorship_request(
    request_id: str,
    payload: MentorshipRespondRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await respond_mentorship_request(request_id, payload.decision, current_user)
    return success_response(data=data, message="Mentorship request updated")


@router.get("/mentorship/relationships", response_model=APIResponse[List[Dict[str, Any]]])
async def read_mentorship_relationships(current_user: dict = Depends(get_current_user)):
    data = await list_mentorship_relationships(current_user)
    return success_response(data=data, message="Mentorship relationships fetched")


# --- Shared Learning Sessions ---
@router.get("/sessions", response_model=APIResponse[List[Dict[str, Any]]])
async def read_sessions(current_user: dict = Depends(get_current_user)):
    data = await list_learning_sessions(current_user)
    return success_response(data=data, message="Sessions fetched")


@router.post(
    "/sessions",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def create_session(
    payload: LearningSessionCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await create_learning_session(payload, current_user)
    return success_response(data=data, message="Session scheduled")


@router.get("/sessions/{session_id}", response_model=APIResponse[Dict[str, Any]])
async def read_session_detail(
    session_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await get_learning_session(session_id, current_user)
    return success_response(data=data, message="Session fetched")


@router.put(
    "/sessions/{session_id}",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def edit_session(
    session_id: str,
    payload: LearningSessionUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await update_or_cancel_learning_session(session_id, payload, cancel=False, user=current_user)
    return success_response(data=data, message="Session updated")


@router.post(
    "/sessions/{session_id}/cancel",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def cancel_session(
    session_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await update_or_cancel_learning_session(session_id, None, cancel=True, user=current_user)
    return success_response(data=data, message="Session cancelled")
