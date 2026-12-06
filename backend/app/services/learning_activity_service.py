import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.exceptions import AppException
from app.schemas.progress_schemas import ALLOWED_ACTIVITY_TYPES
from app.services.database_service import DatabaseService


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 500) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


def serialize_activity(doc: Dict[str, Any]) -> Dict[str, Any]:
    occurred_at = doc.get("occurred_at")
    created_at = doc.get("created_at")
    return {
        "id": str(doc.get("_id", "")),
        "activity_id": doc.get("activity_id") or str(doc.get("_id", "")),
        "user_id": str(doc.get("user_id", "")),
        "activity_type": doc.get("activity_type", ""),
        "entity_type": doc.get("entity_type", ""),
        "entity_id": str(doc.get("entity_id", "")),
        "skill_id": str(doc["skill_id"]) if doc.get("skill_id") else None,
        "duration_minutes": int(doc.get("duration_minutes", 0)),
        "metadata": doc.get("metadata") or {},
        "occurred_at": occurred_at.isoformat() if hasattr(occurred_at, "isoformat") else occurred_at,
        "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else created_at,
    }


async def record_learning_activity(
    user_id: str,
    activity_type: str,
    entity_type: str,
    entity_id: str,
    skill_id: Optional[str] = None,
    duration_minutes: int = 0,
    metadata: Optional[Dict[str, Any]] = None,
    deduplicate: bool = False,
    occurred_at: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Record a verified backend learning activity event for a user."""
    if activity_type not in ALLOWED_ACTIVITY_TYPES:
        raise AppException(
            message=f"Invalid learning activity type: {activity_type}",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_ACTIVITY_TYPE",
        )
    if not is_valid_uuid(user_id):
        raise AppException(
            message="Invalid user ID.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_USER_ID",
        )

    db = DatabaseService.get_db()
    user_oid = parse_uuid(user_id)
    entity_id_str = str(entity_id)

    if deduplicate:
        existing = await db.learning_activity.find_one(
            {
                "user_id": user_oid,
                "activity_type": activity_type,
                "entity_type": entity_type,
                "entity_id": entity_id_str,
            }
        )
        if existing:
            return serialize_activity(existing)

    now = datetime.now(timezone.utc)
    event_time = occurred_at or now
    doc = {
        "activity_id": str(uuid.uuid4()),
        "user_id": user_oid,
        "activity_type": activity_type,
        "entity_type": entity_type,
        "entity_id": entity_id_str,
        "skill_id": str(skill_id) if skill_id else None,
        "duration_minutes": max(0, int(duration_minutes)),
        "metadata": dict(metadata or {}),
        "occurred_at": event_time,
        "created_at": now,
    }
    res = await db.learning_activity.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize_activity(doc)


async def list_user_learning_activity(
    user: Dict[str, Any],
    limit: int = 100,
    activity_type: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Return authenticated user's recorded learning activity sorted newest first."""
    db = DatabaseService.get_db()
    query: Dict[str, Any] = {"user_id": parse_uuid(user["id"])}
    if activity_type:
        query["activity_type"] = activity_type

    docs = await _find_all(db.learning_activity, query, limit=max(1, min(limit, 500)))
    docs.sort(
        key=lambda d: d.get("occurred_at") or d.get("created_at") or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )
    return [serialize_activity(d) for d in docs]
