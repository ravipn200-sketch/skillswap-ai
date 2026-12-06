from uuid import UUID
from datetime import datetime, timezone
from typing import Any, Dict, List
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.exceptions import AppException
from app.schemas.community_schemas import ReportCreateRequest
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


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 300) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


async def _is_blocked(user_a: UUID, user_b: UUID) -> bool:
    db = DatabaseService.get_db()
    b1 = await db.user_blocks.find_one({"blocker_id": user_a, "blocked_id": user_b})
    b2 = await db.user_blocks.find_one({"blocker_id": user_b, "blocked_id": user_a})
    return bool(b1 or b2)


async def _are_connected(user_a: UUID, user_b: UUID) -> bool:
    """Verify users have an accepted mentorship relationship or active skill exchange."""
    db = DatabaseService.get_db()
    rels = await _find_all(db.mentorship_relationships, {"status": "active"}, limit=300)
    for r in rels:
        pair = {r["mentor_id"], r["learner_id"]}
        if pair == {user_a, user_b}:
            return True

    direct = await _find_all(db.match_recommendations, {"status": "active"}, limit=300)
    for d in direct:
        if user_a in d.get("participant_ids", []) and user_b in d.get("participant_ids", []):
            return True

    groups = await _find_all(db.exchange_groups, {"status": "active"}, limit=300)
    for g in groups:
        if user_a in g.get("participant_ids", []) and user_b in g.get("participant_ids", []):
            return True

    return False


async def start_or_get_conversation(recipient_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    me_oid = parse_uuid(user["id"])
    other_oid = _oid(recipient_id, "recipient ID")
    if me_oid == other_oid:
        raise AppException("Cannot message yourself.", status.HTTP_400_BAD_REQUEST, "SELF_MESSAGE")

    if await _is_blocked(me_oid, other_oid):
        raise AppException("Messaging is blocked between these users.", status.HTTP_403_FORBIDDEN, "USER_BLOCKED")

    if not await _are_connected(me_oid, other_oid):
        raise AppException(
            "Private messaging is available only between accepted mentorship or skill-exchange connections.",
            status.HTTP_403_FORBIDDEN,
            "CONNECTION_REQUIRED",
        )

    pair_sorted = sorted([me_oid, other_oid])
    for conv in await _find_all(db.message_conversations, {}, limit=300):
        if sorted(conv.get("participant_ids", [])) == pair_sorted:
            return await _serialize_conversation(conv, user["id"])

    other_user = await db.users.find_one({"_id": other_oid})
    now = datetime.now(timezone.utc)
    doc = {
        "participant_ids": pair_sorted,
        "participant_names": {
            user["id"]: user.get("full_name", "User"),
            str(other_oid): (other_user or {}).get("full_name", "Connection"),
        },
        "created_at": now,
        "updated_at": now,
    }
    res = await db.message_conversations.insert_one(doc)
    doc["_id"] = res.inserted_id
    return await _serialize_conversation(doc, user["id"])


async def _serialize_conversation(doc: Dict[str, Any], my_user_id: str) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    msgs = await _find_all(db.messages, {"conversation_id": doc["_id"]}, limit=300)
    unread = sum(1 for m in msgs if str(m["sender_id"]) != my_user_id and not m.get("is_read", False))
    last_msg = msgs[-1]["content"] if msgs else ""
    return {
        "conversation_id": str(doc["_id"]),
        "participant_ids": [str(p) for p in doc.get("participant_ids", [])],
        "participant_names": doc.get("participant_names", {}),
        "last_message": last_msg,
        "unread_count": unread,
        "updated_at": doc["updated_at"],
    }


async def list_my_conversations(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    me_oid = parse_uuid(user["id"])
    all_convs = await _find_all(db.message_conversations, {}, limit=300)
    mine = [c for c in all_convs if me_oid in c.get("participant_ids", [])]
    mine.sort(key=lambda c: c["updated_at"].timestamp(), reverse=True)
    return [await _serialize_conversation(c, user["id"]) for c in mine]


async def get_conversation_messages(conversation_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(conversation_id, "conversation ID")
    conv = await db.message_conversations.find_one({"_id": c_oid})
    if not conv:
        raise AppException("Conversation not found.", status.HTTP_404_NOT_FOUND, "NOT_FOUND")
    if parse_uuid(user["id"]) not in conv.get("participant_ids", []):
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    msgs = await _find_all(db.messages, {"conversation_id": c_oid}, limit=300)
    msgs.sort(key=lambda m: m["created_at"].timestamp())
    for m in msgs:
        if str(m["sender_id"]) != user["id"] and not m.get("is_read", False):
            await db.messages.update_one({"_id": m["_id"]}, {"$set": {"is_read": True}})
            m["is_read"] = True

    return {
        "conversation": await _serialize_conversation(conv, user["id"]),
        "messages": [
            {
                "message_id": str(m["_id"]),
                "conversation_id": str(m["conversation_id"]),
                "sender_id": str(m["sender_id"]),
                "content": m["content"],
                "is_read": bool(m.get("is_read", False)),
                "created_at": m["created_at"],
            }
            for m in msgs
        ],
    }


async def send_private_message(
    conversation_id: str,
    content: str,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(conversation_id, "conversation ID")
    conv = await db.message_conversations.find_one({"_id": c_oid})
    if not conv:
        raise AppException("Conversation not found.", status.HTTP_404_NOT_FOUND, "NOT_FOUND")

    me_oid = parse_uuid(user["id"])
    if me_oid not in conv.get("participant_ids", []):
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    other_oids = [p for p in conv.get("participant_ids", []) if p != me_oid]
    for other_oid in other_oids:
        if await _is_blocked(me_oid, other_oid):
            raise AppException("Messaging is blocked with this user.", status.HTTP_403_FORBIDDEN, "USER_BLOCKED")

    now = datetime.now(timezone.utc)
    doc = {
        "conversation_id": c_oid,
        "sender_id": me_oid,
        "content": content.strip(),
        "is_read": False,
        "created_at": now,
    }
    res = await db.messages.insert_one(doc)
    await db.message_conversations.update_one({"_id": c_oid}, {"$set": {"updated_at": now}})

    for other_oid in other_oids:
        await create_notification(
            user_id=other_oid,
            notification_type="private_message",
            title="New Private Message",
            message=f"{user.get('full_name', 'Connection')}: {doc['content'][:60]}",
            link=f"/dashboard/messages/{c_oid}",
        )

    return {
        "message_id": str(res.inserted_id),
        "conversation_id": str(c_oid),
        "sender_id": user["id"],
        "content": doc["content"],
        "is_read": False,
        "created_at": now,
    }


async def block_user(target_user_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    me_oid = parse_uuid(user["id"])
    target_oid = _oid(target_user_id, "user ID")
    if me_oid == target_oid:
        raise AppException("Cannot block yourself.", status.HTTP_400_BAD_REQUEST, "SELF_BLOCK")

    await db.user_blocks.update_one(
        {"blocker_id": me_oid, "blocked_id": target_oid},
        {"$setOnInsert": {"blocker_id": me_oid, "blocked_id": target_oid, "created_at": datetime.now(timezone.utc)}},
        upsert=True,
    )


async def unblock_user(target_user_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    target_oid = _oid(target_user_id, "user ID")
    await db.user_blocks.delete_many({"blocker_id": parse_uuid(user["id"]), "blocked_id": target_oid})


async def submit_content_report(payload: ReportCreateRequest, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    target_oid = _oid(payload.target_id, "target ID")
    now = datetime.now(timezone.utc)
    doc = {
        "reporter_id": parse_uuid(user["id"]),
        "target_type": payload.target_type,
        "target_id": target_oid,
        "reason": payload.reason,
        "details": payload.details.strip(),
        "status": "open",
        "created_at": now,
    }
    res = await db.content_reports.insert_one(doc)
    return {
        "report_id": str(res.inserted_id),
        "target_type": payload.target_type,
        "target_id": str(target_oid),
        "reason": payload.reason,
        "status": "open",
        "created_at": now,
    }
