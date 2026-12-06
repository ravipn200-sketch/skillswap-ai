import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid

from app.services.database_service import DatabaseService

_SENSITIVE_KEYS = {
    "password",
    "password_hash",
    "token",
    "access_token",
    "jwt",
    "secret",
    "api_key",
    "ai_api_key",
}


def _sanitize_metadata(metadata: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not metadata:
        return {}
    clean: Dict[str, Any] = {}
    for k, v in metadata.items():
        if str(k).lower() in _SENSITIVE_KEYS:
            continue
        clean[k] = v
    return clean


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 200) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


def serialize_audit_log(doc: Dict[str, Any]) -> Dict[str, Any]:
    ts = doc.get("timestamp")
    return {
        "id": str(doc.get("_id", "")),
        "audit_id": doc.get("audit_id", ""),
        "actor_user_id": str(doc.get("actor_user_id", "")),
        "actor_role": doc.get("actor_role", ""),
        "action": doc.get("action", ""),
        "entity_type": doc.get("entity_type", ""),
        "entity_id": str(doc.get("entity_id", "")),
        "reason": doc.get("reason"),
        "metadata": doc.get("metadata") or {},
        "timestamp": ts.isoformat() if hasattr(ts, "isoformat") else ts,
    }


async def record_admin_audit(
    actor_user: Dict[str, Any],
    action: str,
    entity_type: str,
    entity_id: str,
    reason: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Append an immutable administrative audit record."""
    db = DatabaseService.get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "audit_id": f"AUD-{uuid.uuid4().hex[:12].upper()}",
        "actor_user_id": parse_uuid(actor_user["id"]) if is_valid_uuid(actor_user["id"]) else actor_user["id"],
        "actor_role": actor_user.get("role", "unknown"),
        "action": action,
        "entity_type": entity_type,
        "entity_id": str(entity_id),
        "reason": reason,
        "metadata": _sanitize_metadata(metadata),
        "timestamp": now,
    }
    res = await db.admin_audit_logs.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize_audit_log(doc)


async def list_admin_audit_logs(
    limit: int = 100,
    action: Optional[str] = None,
    entity_type: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Read-only retrieval of append-only administrative audit logs."""
    db = DatabaseService.get_db()
    query: Dict[str, Any] = {}
    if action:
        query["action"] = action
    if entity_type:
        query["entity_type"] = entity_type
    docs = await _find_all(db.admin_audit_logs, query, limit=max(1, min(limit, 500)))
    docs.sort(
        key=lambda d: d.get("timestamp") or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )
    return [serialize_audit_log(d) for d in docs]
