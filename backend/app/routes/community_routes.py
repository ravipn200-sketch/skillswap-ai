from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query, status

from app.core.csrf import verify_csrf_if_cookie_auth
from app.core.rate_limiter import community_post_rate_limiter
from app.routes.auth import get_current_user
from app.routes.skills import get_optional_user
from app.schemas.common import APIResponse
from app.schemas.community_schemas import (
    CommentCreateRequest,
    CommunityCreateRequest,
    CommunityUpdateRequest,
    ModeratorAssignRequest,
    PostCreateRequest,
    PostUpdateRequest,
    ReactionRequest,
)
from app.services.community_service import (
    add_post_comment,
    assign_moderator,
    create_community,
    create_community_post,
    delete_community_post,
    get_community_detail,
    join_community,
    leave_community,
    list_communities,
    list_community_members,
    list_community_posts,
    toggle_post_reaction,
    update_community,
    update_community_post,
)
from app.utils.responses import success_response

router = APIRouter(tags=["Learning Communities & Forum"])


@router.get("/communities", response_model=APIResponse[Dict[str, Any]])
async def read_communities(
    q: str = Query(default="", max_length=100),
    category: Optional[str] = None,
    my_only: bool = False,
    sort: str = Query(default="popular", pattern="^(popular|newest)$"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=12, ge=1, le=50),
    current_user: Optional[dict] = Depends(get_optional_user),
):
    data = await list_communities(
        q=q,
        category=category,
        my_only=my_only,
        sort=sort,
        page=page,
        limit=limit,
        user_id=current_user["id"] if current_user else None,
    )
    return success_response(data=data, message="Communities fetched")


@router.post(
    "/communities",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def create_new_community(
    payload: CommunityCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await create_community(payload, current_user)
    return success_response(data=data, message="Community created")


@router.get("/communities/{community_id}", response_model=APIResponse[Dict[str, Any]])
async def read_community_detail(
    community_id: str,
    current_user: Optional[dict] = Depends(get_optional_user),
):
    data = await get_community_detail(
        community_id,
        user_id=current_user["id"] if current_user else None,
    )
    return success_response(data=data, message="Community fetched")


@router.put(
    "/communities/{community_id}",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def edit_community(
    community_id: str,
    payload: CommunityUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await update_community(community_id, payload, current_user)
    return success_response(data=data, message="Community updated")


@router.post(
    "/communities/{community_id}/moderators",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def set_community_moderator(
    community_id: str,
    payload: ModeratorAssignRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await assign_moderator(community_id, payload, current_user)
    return success_response(data=data, message="Member role updated")


@router.post(
    "/communities/{community_id}/join",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def join_community_route(
    community_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await join_community(community_id, current_user)
    return success_response(data=data, message="Joined community")


@router.post(
    "/communities/{community_id}/leave",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def leave_community_route(
    community_id: str,
    current_user: dict = Depends(get_current_user),
):
    await leave_community(community_id, current_user)
    return success_response(data=None, message="Left community")


@router.get("/communities/{community_id}/members", response_model=APIResponse[List[Dict[str, Any]]])
async def read_community_members(
    community_id: str,
    current_user: dict = Depends(get_current_user),
):
    data = await list_community_members(community_id, current_user)
    return success_response(data=data, message="Members fetched")


@router.get("/communities/{community_id}/posts", response_model=APIResponse[Dict[str, Any]])
async def read_community_posts(
    community_id: str,
    q: str = Query(default="", max_length=100),
    post_type: Optional[str] = None,
    sort: str = Query(default="recent", pattern="^(recent|popular|unanswered)$"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=15, ge=1, le=50),
    current_user: Optional[dict] = Depends(get_optional_user),
):
    data = await list_community_posts(
        community_id,
        q=q,
        post_type=post_type,
        sort=sort,
        page=page,
        limit=limit,
        user_id=current_user["id"] if current_user else None,
    )
    return success_response(data=data, message="Posts fetched")


@router.post(
    "/communities/{community_id}/posts",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth), Depends(community_post_rate_limiter)],
)
async def create_post(
    community_id: str,
    payload: PostCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await create_community_post(community_id, payload, current_user)
    return success_response(data=data, message="Post created")


@router.put(
    "/posts/{post_id}",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def edit_post(
    post_id: str,
    payload: PostUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await update_community_post(post_id, payload, current_user)
    return success_response(data=data, message="Post updated")


@router.delete(
    "/posts/{post_id}",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def remove_post(
    post_id: str,
    current_user: dict = Depends(get_current_user),
):
    await delete_community_post(post_id, current_user)
    return success_response(data=None, message="Post deleted")


@router.post(
    "/posts/{post_id}/comments",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def comment_on_post(
    post_id: str,
    payload: CommentCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await add_post_comment(post_id, payload, current_user)
    return success_response(data=data, message="Comment added")


@router.post(
    "/posts/{post_id}/reactions",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def react_to_post(
    post_id: str,
    payload: ReactionRequest,
    current_user: dict = Depends(get_current_user),
):
    data = await toggle_post_reaction(post_id, payload, current_user)
    return success_response(data=data, message="Reaction updated")
