from uuid import UUID
import math
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.exceptions import AppException
from app.models.course import slugify_title
from app.schemas.community_schemas import (
    CommentCreateRequest,
    CommunityCreateRequest,
    CommunityUpdateRequest,
    ModeratorAssignRequest,
    PostCreateRequest,
    PostUpdateRequest,
    ReactionRequest,
)
from app.services.database_service import DatabaseService
from app.services.notification_service import create_notification


def _oid(raw: str, label: str = "ID") -> UUID:
    if not is_valid_uuid(raw):
        raise AppException(
            f"Invalid {label} format.",
            status.HTTP_400_BAD_REQUEST,
            f"INVALID_{label.upper().replace(' ', '_')}",
        )
    return parse_uuid(raw)


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 500) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


async def _get_membership(community_oid: UUID, user_id: Optional[str]) -> Optional[Dict[str, Any]]:
    if not user_id or not is_valid_uuid(user_id):
        return None
    db = DatabaseService.get_db()
    return await db.community_members.find_one(
        {"community_id": community_oid, "user_id": parse_uuid(user_id)}
    )


async def _serialize_community(
    doc: Dict[str, Any],
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = doc["_id"]
    members = await _find_all(db.community_members, {"community_id": c_oid}, limit=2000)
    posts = await _find_all(db.community_posts, {"community_id": c_oid}, limit=500)
    my_mem = await _get_membership(c_oid, user_id)

    return {
        "community_id": str(c_oid),
        "name": doc.get("name", ""),
        "slug": doc.get("slug", ""),
        "description": doc.get("description", ""),
        "category": doc.get("category", ""),
        "related_skill_ids": [str(s) for s in doc.get("related_skill_ids", [])],
        "cover_image": doc.get("cover_image"),
        "visibility": doc.get("visibility", "public"),
        "rules": doc.get("rules", []),
        "require_approval": bool(doc.get("require_approval", False)),
        "archived": bool(doc.get("archived", False)),
        "creator_id": str(doc["creator_id"]),
        "creator_name": doc.get("creator_name", "Creator"),
        "member_count": len(members),
        "post_count": len(posts),
        "is_member": my_mem is not None,
        "my_role": my_mem.get("role") if my_mem else None,
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }


async def create_community(payload: CommunityCreateRequest, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    base_slug = slugify_title(payload.name)
    slug = base_slug
    idx = 1
    while await db.communities.find_one({"slug": slug}):
        idx += 1
        slug = f"{base_slug}-{idx}"

    skill_oids = [_oid(s, "skill ID") for s in payload.related_skill_ids if is_valid_uuid(s)]
    now = datetime.now(timezone.utc)
    doc = {
        "name": payload.name.strip(),
        "slug": slug,
        "description": payload.description.strip(),
        "category": payload.category.strip(),
        "related_skill_ids": skill_oids,
        "cover_image": payload.cover_image,
        "visibility": payload.visibility,
        "rules": payload.rules,
        "require_approval": payload.require_approval,
        "archived": False,
        "creator_id": parse_uuid(user["id"]),
        "creator_name": user.get("full_name", "Creator"),
        "created_at": now,
        "updated_at": now,
    }
    res = await db.communities.insert_one(doc)
    doc["_id"] = res.inserted_id

    await db.community_members.insert_one(
        {
            "community_id": doc["_id"],
            "user_id": parse_uuid(user["id"]),
            "full_name": user.get("full_name", "Owner"),
            "role": "owner",
            "joined_at": now,
        }
    )
    return await _serialize_community(doc, user_id=user["id"])


async def list_communities(
    q: str = "",
    category: Optional[str] = None,
    my_only: bool = False,
    sort: str = "popular",
    page: int = 1,
    limit: int = 12,
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    all_docs = await _find_all(db.communities, {"archived": False}, limit=500)

    my_comm_ids = set()
    if user_id and is_valid_uuid(user_id):
        my_mems = await _find_all(db.community_members, {"user_id": parse_uuid(user_id)}, limit=200)
        my_comm_ids = {str(m["community_id"]) for m in my_mems}

    q_lower = q.strip().lower()
    filtered = []
    for doc in all_docs:
        cid = str(doc["_id"])
        is_member = cid in my_comm_ids
        if doc.get("visibility") != "public" and not is_member:
            continue
        if my_only and not is_member:
            continue
        if category and doc.get("category", "").lower() != category.strip().lower():
            continue
        if q_lower:
            hay = f"{doc.get('name', '')} {doc.get('description', '')} {doc.get('category', '')}".lower()
            if q_lower not in hay:
                continue
        filtered.append(doc)

    enriched = [await _serialize_community(d, user_id=user_id) for d in filtered]
    if sort == "newest":
        enriched.sort(key=lambda c: c["created_at"].timestamp(), reverse=True)
    else:
        enriched.sort(key=lambda c: (c["member_count"] + c["post_count"]), reverse=True)

    total = len(enriched)
    safe_limit = max(1, min(50, limit))
    total_pages = max(1, math.ceil(total / safe_limit)) if total > 0 else 1
    safe_page = max(1, min(page, total_pages))
    start = (safe_page - 1) * safe_limit
    return {
        "items": enriched[start : start + safe_limit],
        "total": total,
        "page": safe_page,
        "limit": safe_limit,
        "total_pages": total_pages,
    }


async def get_community_detail(community_id: str, user_id: Optional[str] = None) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    doc = await db.communities.find_one({"_id": c_oid})
    if not doc:
        raise AppException("Community not found.", status.HTTP_404_NOT_FOUND, "COMMUNITY_NOT_FOUND")

    my_mem = await _get_membership(c_oid, user_id)
    if doc.get("visibility") != "public" and not my_mem:
        raise AppException("Access to this private community is restricted.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    return await _serialize_community(doc, user_id=user_id)


async def update_community(
    community_id: str,
    payload: CommunityUpdateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    doc = await db.communities.find_one({"_id": c_oid})
    if not doc:
        raise AppException("Community not found.", status.HTTP_404_NOT_FOUND, "COMMUNITY_NOT_FOUND")

    mem = await _get_membership(c_oid, user["id"])
    if not mem or mem.get("role") not in {"owner", "moderator"}:
        raise AppException("Only owners or moderators can update community settings.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    updates = payload.model_dump(exclude_unset=True)
    updates["updated_at"] = datetime.now(timezone.utc)
    await db.communities.update_one({"_id": c_oid}, {"$set": updates})
    updated = await db.communities.find_one({"_id": c_oid})
    return await _serialize_community(updated, user_id=user["id"])


async def assign_moderator(
    community_id: str,
    payload: ModeratorAssignRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    my_mem = await _get_membership(c_oid, user["id"])
    if not my_mem or my_mem.get("role") != "owner":
        raise AppException("Only the community owner can manage moderators.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    target_oid = _oid(payload.user_id, "user ID")
    target_mem = await db.community_members.find_one({"community_id": c_oid, "user_id": target_oid})
    if not target_mem:
        raise AppException("Target user is not a member of this community.", status.HTTP_404_NOT_FOUND, "MEMBER_NOT_FOUND")

    await db.community_members.update_one(
        {"_id": target_mem["_id"]},
        {"$set": {"role": payload.role}},
    )
    return {"user_id": payload.user_id, "role": payload.role}


async def join_community(community_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    doc = await db.communities.find_one({"_id": c_oid})
    if not doc:
        raise AppException("Community not found.", status.HTTP_404_NOT_FOUND, "COMMUNITY_NOT_FOUND")

    if doc.get("visibility") == "invite_only":
        raise AppException("This community is invite-only.", status.HTTP_403_FORBIDDEN, "INVITE_ONLY")

    existing = await _get_membership(c_oid, user["id"])
    if existing:
        raise AppException("You are already a member of this community.", status.HTTP_409_CONFLICT, "ALREADY_MEMBER")

    await db.community_members.insert_one(
        {
            "community_id": c_oid,
            "user_id": parse_uuid(user["id"]),
            "full_name": user.get("full_name", "Member"),
            "role": "member",
            "joined_at": datetime.now(timezone.utc),
        }
    )
    return await _serialize_community(doc, user_id=user["id"])


async def leave_community(community_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    mem = await _get_membership(c_oid, user["id"])
    if not mem:
        raise AppException("You are not a member of this community.", status.HTTP_404_NOT_FOUND, "NOT_MEMBER")
    if mem.get("role") == "owner":
        raise AppException("Community owner cannot leave without transferring or deleting.", status.HTTP_400_BAD_REQUEST, "OWNER_CANNOT_LEAVE")
    await db.community_members.delete_many({"community_id": c_oid, "user_id": parse_uuid(user["id"])})


async def list_community_members(community_id: str, user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    doc = await db.communities.find_one({"_id": c_oid})
    if not doc:
        raise AppException("Community not found.", status.HTTP_404_NOT_FOUND, "COMMUNITY_NOT_FOUND")

    mem = await _get_membership(c_oid, user["id"])
    if doc.get("visibility") != "public" and not mem:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    members = await _find_all(db.community_members, {"community_id": c_oid}, limit=500)
    return [
        {
            "user_id": str(m["user_id"]),
            "full_name": m.get("full_name", "Member"),
            "role": m.get("role", "member"),
            "joined_at": m.get("joined_at"),
        }
        for m in members
    ]


async def _serialize_post(post: Dict[str, Any], user_id: Optional[str] = None) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    p_oid = post["_id"]
    comments = await _find_all(db.community_comments, {"post_id": p_oid}, limit=300)
    reactions = await _find_all(db.community_reactions, {"post_id": p_oid}, limit=500)
    liked_by_me = bool(
        user_id and any(str(r["user_id"]) == user_id for r in reactions)
    )
    return {
        "post_id": str(p_oid),
        "community_id": str(post["community_id"]),
        "author_id": str(post["author_id"]),
        "author_name": post.get("author_name", "Member"),
        "title": post.get("title", ""),
        "content": post.get("content", ""),
        "post_type": post.get("post_type", "general"),
        "attachment_name": post.get("attachment_name"),
        "attachment_url": post.get("attachment_url"),
        "pinned": bool(post.get("pinned", False)),
        "comment_count": len(comments),
        "reaction_count": len(reactions),
        "liked_by_me": liked_by_me,
        "comments": [
            {
                "comment_id": str(c["_id"]),
                "author_id": str(c["author_id"]),
                "author_name": c.get("author_name", "Member"),
                "content": c["content"],
                "created_at": c["created_at"],
            }
            for c in sorted(comments, key=lambda x: x["created_at"].timestamp())
        ],
        "created_at": post["created_at"],
        "updated_at": post["updated_at"],
    }


async def list_community_posts(
    community_id: str,
    q: str = "",
    post_type: Optional[str] = None,
    sort: str = "recent",
    page: int = 1,
    limit: int = 15,
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    comm = await db.communities.find_one({"_id": c_oid})
    if not comm:
        raise AppException("Community not found.", status.HTTP_404_NOT_FOUND, "COMMUNITY_NOT_FOUND")

    mem = await _get_membership(c_oid, user_id)
    if comm.get("visibility") != "public" and not mem:
        raise AppException("Join this private community to view discussions.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    posts = await _find_all(db.community_posts, {"community_id": c_oid}, limit=500)
    q_lower = q.strip().lower()
    filtered = []
    for p in posts:
        if p.get("removed"):
            continue
        if post_type and p.get("post_type") != post_type:
            continue
        if q_lower and q_lower not in f"{p.get('title', '')} {p.get('content', '')}".lower():
            continue
        filtered.append(p)

    enriched = [await _serialize_post(p, user_id=user_id) for p in filtered]
    if sort == "popular":
        enriched.sort(key=lambda p: (p["pinned"], p["reaction_count"] + p["comment_count"]), reverse=True)
    elif sort == "unanswered":
        enriched = [p for p in enriched if p["comment_count"] == 0]
        enriched.sort(key=lambda p: p["created_at"].timestamp(), reverse=True)
    else:
        enriched.sort(key=lambda p: (p["pinned"], p["created_at"].timestamp()), reverse=True)

    total = len(enriched)
    start = (max(1, page) - 1) * limit
    return {
        "items": enriched[start : start + limit],
        "total": total,
        "page": page,
        "limit": limit,
    }


async def create_community_post(
    community_id: str,
    payload: PostCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(community_id, "community ID")
    comm = await db.communities.find_one({"_id": c_oid})
    if not comm:
        raise AppException("Community not found.", status.HTTP_404_NOT_FOUND, "COMMUNITY_NOT_FOUND")

    mem = await _get_membership(c_oid, user["id"])
    if not mem:
        raise AppException("Join this community before posting.", status.HTTP_403_FORBIDDEN, "MEMBERSHIP_REQUIRED")

    now = datetime.now(timezone.utc)
    doc = {
        "community_id": c_oid,
        "author_id": parse_uuid(user["id"]),
        "author_name": user.get("full_name", "Member"),
        "title": payload.title.strip(),
        "content": payload.content.strip(),
        "post_type": payload.post_type,
        "attachment_name": payload.attachment_name,
        "attachment_url": payload.attachment_url,
        "pinned": False,
        "removed": False,
        "created_at": now,
        "updated_at": now,
    }
    res = await db.community_posts.insert_one(doc)
    doc["_id"] = res.inserted_id
    return await _serialize_post(doc, user_id=user["id"])


async def update_community_post(
    post_id: str,
    payload: PostUpdateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    p_oid = _oid(post_id, "post ID")
    post = await db.community_posts.find_one({"_id": p_oid})
    if not post:
        raise AppException("Post not found.", status.HTTP_404_NOT_FOUND, "POST_NOT_FOUND")

    mem = await _get_membership(post["community_id"], user["id"])
    is_author = str(post["author_id"]) == user["id"]
    is_mod = bool(mem and mem.get("role") in {"owner", "moderator"})

    if not is_author and not is_mod:
        raise AppException("You do not have permission to edit this post.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    updates = payload.model_dump(exclude_unset=True)
    if "pinned" in updates and not is_mod:
        raise AppException("Only owners or moderators can pin posts.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
    if ("title" in updates or "content" in updates) and not is_author:
        raise AppException("Only the post author can edit post content.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    updates["updated_at"] = datetime.now(timezone.utc)
    await db.community_posts.update_one({"_id": p_oid}, {"$set": updates})
    updated = await db.community_posts.find_one({"_id": p_oid})
    return await _serialize_post(updated, user_id=user["id"])


async def delete_community_post(post_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    p_oid = _oid(post_id, "post ID")
    post = await db.community_posts.find_one({"_id": p_oid})
    if not post:
        raise AppException("Post not found.", status.HTTP_404_NOT_FOUND, "POST_NOT_FOUND")

    mem = await _get_membership(post["community_id"], user["id"])
    is_author = str(post["author_id"]) == user["id"]
    is_mod = bool(mem and mem.get("role") in {"owner", "moderator"})
    if not is_author and not is_mod:
        raise AppException("Only the author or a moderator can remove this post.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    await db.community_posts.delete_many({"_id": p_oid})
    if is_mod and not is_author:
        await db.moderation_logs.insert_one(
            {
                "moderator_id": parse_uuid(user["id"]),
                "action": "delete_post",
                "target_id": p_oid,
                "created_at": datetime.now(timezone.utc),
            }
        )


async def add_post_comment(
    post_id: str,
    payload: CommentCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    p_oid = _oid(post_id, "post ID")
    post = await db.community_posts.find_one({"_id": p_oid})
    if not post:
        raise AppException("Post not found.", status.HTTP_404_NOT_FOUND, "POST_NOT_FOUND")

    mem = await _get_membership(post["community_id"], user["id"])
    if not mem:
        raise AppException("Join this community to comment.", status.HTTP_403_FORBIDDEN, "MEMBERSHIP_REQUIRED")

    now = datetime.now(timezone.utc)
    doc = {
        "post_id": p_oid,
        "community_id": post["community_id"],
        "author_id": parse_uuid(user["id"]),
        "author_name": user.get("full_name", "Member"),
        "content": payload.content.strip(),
        "parent_comment_id": payload.parent_comment_id,
        "created_at": now,
    }
    res = await db.community_comments.insert_one(doc)
    if str(post["author_id"]) != user["id"]:
        await create_notification(
            user_id=post["author_id"],
            notification_type="discussion_reply",
            title="New reply on your post",
            message=f"{user.get('full_name', 'Someone')} replied to '{post['title']}'.",
            link=f"/dashboard/community/{post['community_id']}",
        )
    return {
        "comment_id": str(res.inserted_id),
        "post_id": str(p_oid),
        "author_id": user["id"],
        "author_name": doc["author_name"],
        "content": doc["content"],
        "created_at": now,
    }


async def toggle_post_reaction(
    post_id: str,
    payload: ReactionRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    p_oid = _oid(post_id, "post ID")
    post = await db.community_posts.find_one({"_id": p_oid})
    if not post:
        raise AppException("Post not found.", status.HTTP_404_NOT_FOUND, "POST_NOT_FOUND")

    u_oid = parse_uuid(user["id"])
    existing = await db.community_reactions.find_one(
        {"post_id": p_oid, "user_id": u_oid, "reaction_type": payload.reaction_type}
    )
    if existing:
        await db.community_reactions.delete_many({"_id": existing["_id"]})
        reacted = False
    else:
        await db.community_reactions.insert_one(
            {
                "post_id": p_oid,
                "user_id": u_oid,
                "reaction_type": payload.reaction_type,
                "created_at": datetime.now(timezone.utc),
            }
        )
        reacted = True
        if str(post["author_id"]) != user["id"]:
            await create_notification(
                user_id=post["author_id"],
                notification_type="post_reaction",
                title="New reaction on your post",
                message=f"{user.get('full_name', 'Someone')} reacted to '{post['title']}'.",
                link=f"/dashboard/community/{post['community_id']}",
            )

    all_r = await _find_all(db.community_reactions, {"post_id": p_oid}, limit=500)
    return {"reacted": reacted, "reaction_count": len(all_r)}
