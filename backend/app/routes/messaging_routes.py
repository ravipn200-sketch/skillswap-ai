from typing import Any, Dict, List
from fastapi import APIRouter, Depends, Query, status

from app.core.csrf import verify_csrf_if_cookie_auth
from app.core.rate_limiter import messaging_rate_limiter
from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.schemas.community_schemas import (
    ConversationStartRequest,
    PrivateMessageSendRequest,
    ReportCreateRequest,
)
from app.services.messaging_service import (
    block_user,
    get_conversation_messages,
    list_my_conversations,
    send_private_message,
    start_or_get_conversation,
    submit_content_report,
    unblock_user,
)
from app.services.notification_service import (
    delete_notification,
    list_notifications,
    mark_all_notifications_read,
    mark_notification_read,
)
from app.utils.responses import success_response

router = APIRouter(tags=["Private Messaging, Notifications & Safety"])


@router.get("/messages/conversations", response_model=APIResponse[List[Dict[str, Any]]])
async def read_conversations(current_user: dict = Depends(get_current_user)):
    data = await list_my_conversations(current_user)
    return success_response(data=data, message="Conversations fetched")


@router.post(
    "/messages/conversations",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def create_or_open_conversation(
    payload: ConversationStartRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await start_or_get_conversation(payload.recipient_id, current_user)
    return success_response(data=data, message="Conversation ready")


@router.get("/messages/conversations/{conversation_id}", response_model=APIResponse[Dict[str, Any]])
async def read_conversation_detail(
    conversation_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await get_conversation_messages(conversation_id, current_user)
    return success_response(data=data, message="Messages fetched")


@router.post(
    "/messages/conversations/{conversation_id}/messages",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth), Depends(messaging_rate_limiter)],
)
async def post_private_message(
    conversation_id: str,
    payload: PrivateMessageSendRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await send_private_message(conversation_id, payload.content, current_user)
    return success_response(data=data, message="Message sent")


@router.get("/notifications", response_model=APIResponse[Dict[str, Any]])
async def read_notifications(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
):
    data = await list_notifications(current_user, page=page, limit=limit)
    return success_response(data=data, message="Notifications fetched")


@router.post(
    "/notifications/{notification_id}/read",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def read_single_notification(
    notification_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await mark_notification_read(notification_id, current_user)
    return success_response(data=data, message="Notification marked as read")


@router.post(
    "/notifications/read-all",
    response_model=APIResponse[Dict[str, int]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def read_all_notifications(current_user: dict = Depends(get_current_user)):
    count = await mark_all_notifications_read(current_user)
    return success_response(data={"updated": count}, message="All notifications marked as read")


@router.delete(
    "/notifications/{notification_id}",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def remove_notification(
    notification_id: str,
    current_user: dict = Depends(get_current_user),
):
    await delete_notification(notification_id, current_user)
    return success_response(data=None, message="Notification deleted")


@router.post(
    "/reports",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def create_report(
    payload: ReportCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await submit_content_report(payload, current_user)
    return success_response(data=data, message="Report submitted")


@router.post(
    "/users/{user_id}/block",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def block_user_route(
    user_id: str,
    current_user: dict = Depends(get_current_user),
):
    await block_user(user_id, current_user)
    return success_response(data=None, message="User blocked")


@router.delete(
    "/users/{user_id}/block",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def unblock_user_route(
    user_id: str,
    current_user: dict = Depends(get_current_user),
):
    await unblock_user(user_id, current_user)
    return success_response(data=None, message="User unblocked")
