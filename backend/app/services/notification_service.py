from uuid import UUID
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.exceptions import AppException
from app.services.database_service import DatabaseService


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 200) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


async def create_notification(
    user_id: UUID,
    notification_type: str,
    title: str,
    message: str,
    link: Optional[str] = None,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user_id,
        "notification_type": notification_type,
        "title": title,
        "message": message,
        "link": link,
        "is_read": False,
        "created_at": now,
    }
    res = await db.notifications.insert_one(doc)
    doc["_id"] = res.inserted_id
    return _serialize_notification(doc)


def _serialize_notification(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "notification_id": str(doc["_id"]),
        "user_id": str(doc["user_id"]),
        "notification_type": doc.get("notification_type", "general"),
        "title": doc.get("title", ""),
        "message": doc.get("message", ""),
        "link": doc.get("link"),
        "is_read": bool(doc.get("is_read", False)),
        "created_at": doc.get("created_at"),
    }


async def list_notifications(
    user: Dict[str, Any],
    page: int = 1,
    limit: int = 20,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.notifications, {"user_id": parse_uuid(user["id"])}, limit=300)
    docs.sort(
        key=lambda d: d["created_at"].timestamp() if d.get("created_at") else 0.0,
        reverse=True,
    )
    total = len(docs)
    unread_count = sum(1 for d in docs if not d.get("is_read", False))
    start = (max(1, page) - 1) * limit
    return {
        "items": [_serialize_notification(d) for d in docs[start : start + limit]],
        "total": total,
        "unread_count": unread_count,
        "page": page,
        "limit": limit,
    }


async def mark_notification_read(notification_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    if not is_valid_uuid(notification_id):
        raise AppException("Invalid notification ID.", status.HTTP_400_BAD_REQUEST, "INVALID_ID")
    db = DatabaseService.get_db()
    n_oid = parse_uuid(notification_id)
    doc = await db.notifications.find_one({"_id": n_oid})
    if not doc:
        raise AppException("Notification not found.", status.HTTP_404_NOT_FOUND, "NOT_FOUND")
    if str(doc["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    await db.notifications.update_one({"_id": n_oid}, {"$set": {"is_read": True}})
    updated = await db.notifications.find_one({"_id": n_oid})
    return _serialize_notification(updated)


async def mark_all_notifications_read(user: Dict[str, Any]) -> int:
    db = DatabaseService.get_db()
    docs = await _find_all(db.notifications, {"user_id": parse_uuid(user["id"])}, limit=500)
    count = 0
    for d in docs:
        if not d.get("is_read", False):
            await db.notifications.update_one({"_id": d["_id"]}, {"$set": {"is_read": True}})
            count += 1
    return count


async def delete_notification(notification_id: str, user: Dict[str, Any]) -> None:
    if not is_valid_uuid(notification_id):
        raise AppException("Invalid notification ID.", status.HTTP_400_BAD_REQUEST, "INVALID_ID")
    db = DatabaseService.get_db()
    n_oid = parse_uuid(notification_id)
    doc = await db.notifications.find_one({"_id": n_oid})
    if not doc:
        raise AppException("Notification not found.", status.HTTP_404_NOT_FOUND, "NOT_FOUND")
    if str(doc["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
    await db.notifications.delete_many({"_id": n_oid})
