from typing import Any, Dict, List
from fastapi import APIRouter, Depends

from app.core.csrf import verify_csrf_if_cookie_auth
from app.core.rate_limiter import matching_rate_limiter
from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.schemas.matching_schemas import (
    CancelOrReportRequest,
    CircularDiscoverRequest,
    CircularDiscoverResponse,
    CircularExchangeOut,
    DirectDiscoverResponse,
    DirectMatchOut,
    ExchangeSessionOut,
    FeedbackCreateRequest,
    MatchPreferencesOut,
    MatchPreferencesUpdate,
    RespondRequest,
    SessionCreateRequest,
)
from app.services.matching_service import (
    cancel_or_report_exchange,
    create_exchange_session,
    discover_circular_exchanges,
    discover_direct_matches,
    get_circular_recommendations,
    get_direct_recommendations,
    get_exchange_detail,
    get_my_exchanges,
    get_or_create_preferences,
    list_exchange_sessions,
    request_direct_match,
    respond_circular_exchange,
    respond_direct_match,
    submit_exchange_feedback,
    update_preferences,
)
from app.utils.responses import success_response

router = APIRouter(tags=["AI Skill Matching & Exchange"])


@router.get("/matching/preferences", response_model=APIResponse[MatchPreferencesOut])
async def read_preferences(current_user: dict = Depends(get_current_user)):
    data = await get_or_create_preferences(current_user)
    return success_response(data=data, message="Matching preferences fetched")


@router.put(
    "/matching/preferences",
    response_model=APIResponse[MatchPreferencesOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def save_preferences(
    payload: MatchPreferencesUpdate,
    current_user: dict = Depends(get_current_user),
):
    data = await update_preferences(current_user, payload)
    return success_response(data=data, message="Matching preferences saved")


@router.post(
    "/matching/direct/discover",
    response_model=APIResponse[DirectDiscoverResponse],
    dependencies=[Depends(verify_csrf_if_cookie_auth), Depends(matching_rate_limiter)],
)
async def run_direct_discovery(current_user: dict = Depends(get_current_user)):
    data = await discover_direct_matches(current_user)
    return success_response(data=data, message="Direct matching completed")


@router.get("/matching/direct/recommendations", response_model=APIResponse[List[DirectMatchOut]])
async def read_direct_recommendations(current_user: dict = Depends(get_current_user)):
    data = await get_direct_recommendations(current_user)
    return success_response(data=data, message="Direct recommendations fetched")


@router.post(
    "/matching/direct/{match_id}/request",
    response_model=APIResponse[DirectMatchOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth), Depends(matching_rate_limiter)],
)
async def send_direct_request(
    match_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await request_direct_match(match_id, current_user)
    return success_response(data=data, message="Match request sent")


@router.post(
    "/matching/direct/{match_id}/respond",
    response_model=APIResponse[DirectMatchOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def respond_to_direct(
    match_id: str,
    payload: RespondRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await respond_direct_match(match_id, payload.decision, current_user)
    return success_response(data=data, message="Response recorded")


@router.post(
    "/matching/circular/discover",
    response_model=APIResponse[CircularDiscoverResponse],
    dependencies=[Depends(verify_csrf_if_cookie_auth), Depends(matching_rate_limiter)],
)
async def run_circular_discovery(
    payload: CircularDiscoverRequest = CircularDiscoverRequest(),
    current_user: dict = Depends(get_current_user),
):
    data = await discover_circular_exchanges(
        current_user,
        min_size=payload.min_cycle_size,
        max_size=payload.max_cycle_size,
    )
    return success_response(data=data, message="Circular exchange discovery completed")


@router.get("/matching/circular/recommendations", response_model=APIResponse[List[CircularExchangeOut]])
async def read_circular_recommendations(current_user: dict = Depends(get_current_user)):
    data = await get_circular_recommendations(current_user)
    return success_response(data=data, message="Circular recommendations fetched")


@router.post(
    "/matching/circular/{exchange_id}/respond",
    response_model=APIResponse[CircularExchangeOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def respond_to_circular(
    exchange_id: str,
    payload: RespondRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await respond_circular_exchange(exchange_id, payload.decision, current_user)
    return success_response(data=data, message="Circular exchange response recorded")


@router.get("/matching/my-exchanges", response_model=APIResponse[Dict[str, Any]])
async def read_my_exchanges(current_user: dict = Depends(get_current_user)):
    data = await get_my_exchanges(current_user)
    return success_response(data=data, message="Exchanges fetched")


@router.get("/matching/{match_id}", response_model=APIResponse[Dict[str, Any]])
async def read_exchange_detail(
    match_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await get_exchange_detail(match_id, current_user)
    return success_response(data=data, message="Exchange detail fetched")


@router.post(
    "/matching/{match_id}/cancel",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def cancel_exchange(
    match_id: str,
    payload: CancelOrReportRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await cancel_or_report_exchange(match_id, payload, current_user)
    return success_response(data=data, message="Exchange updated")


@router.post(
    "/exchanges/{exchange_id}/sessions",
    response_model=APIResponse[ExchangeSessionOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def schedule_session(
    exchange_id: str,
    payload: SessionCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await create_exchange_session(exchange_id, payload, current_user)
    return success_response(data=data, message="Exchange session scheduled")


@router.get("/exchanges/{exchange_id}/sessions", response_model=APIResponse[List[ExchangeSessionOut]])
async def read_sessions(
    exchange_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await list_exchange_sessions(exchange_id, current_user)
    return success_response(data=data, message="Exchange sessions fetched")


@router.post(
    "/exchanges/{exchange_id}/feedback",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def post_feedback(
    exchange_id: str,
    payload: FeedbackCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await submit_exchange_feedback(exchange_id, payload, current_user)
    return success_response(data=data, message="Feedback submitted")
