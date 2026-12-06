from typing import Any, Dict, List
from fastapi import APIRouter, Depends, Query, status

from app.core.csrf import verify_csrf_if_cookie_auth
from app.routes.auth import get_current_user
from app.schemas.ai_schemas import (
    AIQuizGenerateRequest,
    AIQuizPublicOut,
    AIQuizResultOut,
    AIQuizSubmitRequest,
    AIStatusOut,
    ConversationCreateRequest,
    ConversationOut,
    ConversationRenameRequest,
    MessageOut,
    MessageSendRequest,
    RoadmapGenerateRequest,
    RoadmapOut,
    RoadmapSaveRequest,
    RoadmapUpdateRequest,
)
from app.schemas.common import APIResponse
from app.services.ai_service import (
    create_conversation,
    delete_conversation,
    delete_roadmap,
    generate_ai_quiz,
    generate_roadmap_proposal,
    get_ai_status,
    get_roadmap_by_id,
    list_ai_quiz_attempts,
    list_conversations,
    list_messages,
    list_roadmaps,
    rename_conversation,
    save_roadmap,
    send_tutor_message,
    submit_ai_quiz,
    update_roadmap,
)
from app.utils.responses import success_response

router = APIRouter(tags=["AI Tutor, Roadmap & Quiz Generator"])


@router.get("/ai/status", response_model=APIResponse[AIStatusOut])
async def read_ai_status(current_user: dict = Depends(get_current_user)):
    data = await get_ai_status(current_user)
    return success_response(data=data, message="AI provider status fetched")


@router.get("/ai/conversations", response_model=APIResponse[Dict[str, Any]])
async def read_conversations(
    q: str = Query(default="", max_length=100),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
):
    data = await list_conversations(current_user, q=q, page=page, limit=limit)
    return success_response(data=data, message="Conversations fetched")


@router.post(
    "/ai/conversations",
    response_model=APIResponse[ConversationOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def start_conversation(
    payload: ConversationCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await create_conversation(payload, current_user)
    return success_response(data=data, message="Conversation created")


@router.patch(
    "/ai/conversations/{conversation_id}",
    response_model=APIResponse[ConversationOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def update_conversation_title(
    conversation_id: str,
    payload: ConversationRenameRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await rename_conversation(conversation_id, payload.title, current_user)
    return success_response(data=data, message="Conversation renamed")


@router.delete(
    "/ai/conversations/{conversation_id}",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def remove_conversation(
    conversation_id: str,
    current_user: dict = Depends(get_current_user),
):
    await delete_conversation(conversation_id, current_user)
    return success_response(data=None, message="Conversation deleted")


@router.get("/ai/conversations/{conversation_id}/messages", response_model=APIResponse[List[MessageOut]])
async def read_conversation_messages(
    conversation_id: str,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
):
    data = await list_messages(conversation_id, current_user, page=page, limit=limit)
    return success_response(data=data, message="Messages fetched")


@router.post(
    "/ai/conversations/{conversation_id}/messages",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def post_tutor_message(
    conversation_id: str,
    payload: MessageSendRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await send_tutor_message(conversation_id, payload, current_user)
    return success_response(data=data, message="AI response generated")


@router.post(
    "/ai/roadmap/generate",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def generate_roadmap(
    payload: RoadmapGenerateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await generate_roadmap_proposal(payload, current_user)
    return success_response(data=data, message="Roadmap proposal generated")


@router.post(
    "/roadmaps",
    response_model=APIResponse[RoadmapOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def create_saved_roadmap(
    payload: RoadmapSaveRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await save_roadmap(payload, current_user)
    return success_response(data=data, message="Roadmap saved")


@router.get("/roadmaps", response_model=APIResponse[List[RoadmapOut]])
async def read_roadmaps(current_user: dict = Depends(get_current_user)):
    data = await list_roadmaps(current_user)
    return success_response(data=data, message="Roadmaps fetched")


@router.get("/roadmaps/{roadmap_id}", response_model=APIResponse[RoadmapOut])
async def read_roadmap_detail(
    roadmap_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await get_roadmap_by_id(roadmap_id, current_user)
    return success_response(data=data, message="Roadmap fetched")


@router.put(
    "/roadmaps/{roadmap_id}",
    response_model=APIResponse[RoadmapOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def edit_roadmap(
    roadmap_id: str,
    payload: RoadmapUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await update_roadmap(roadmap_id, payload, current_user)
    return success_response(data=data, message="Roadmap updated")


@router.delete(
    "/roadmaps/{roadmap_id}",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def remove_roadmap(
    roadmap_id: str,
    current_user: dict = Depends(get_current_user),
):
    await delete_roadmap(roadmap_id, current_user)
    return success_response(data=None, message="Roadmap deleted")


@router.post(
    "/ai/quiz/generate",
    response_model=APIResponse[AIQuizPublicOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def generate_quiz(
    payload: AIQuizGenerateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await generate_ai_quiz(payload, current_user)
    return success_response(data=data, message="AI quiz generated")


@router.post(
    "/ai/quiz/{quiz_id}/submit",
    response_model=APIResponse[AIQuizResultOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def submit_quiz_answers(
    quiz_id: str,
    payload: AIQuizSubmitRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await submit_ai_quiz(quiz_id, payload, current_user)
    return success_response(data=data, message="Quiz graded")


@router.get("/ai/quiz/attempts", response_model=APIResponse[List[Dict[str, Any]]])
async def read_quiz_attempts(current_user: dict = Depends(get_current_user)):
    data = await list_ai_quiz_attempts(current_user)
    return success_response(data=data, message="AI quiz attempts fetched")
