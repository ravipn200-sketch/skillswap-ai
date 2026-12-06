from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid


def build_default_preferences(user_id: str, profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Build default matching preferences, inheriting availability and languages from onboarding."""
    now = datetime.now(timezone.utc)
    availability = (profile or {}).get("availability") or {}
    learning_prefs = (profile or {}).get("learning_preferences") or {}
    languages = [
        lang.get("language", "")
        for lang in (profile or {}).get("languages", [])
        if lang.get("language")
    ]
    return {
        "user_id": parse_uuid(user_id),
        "preferred_exchange_modes": ["direct", "circular"],
        "minimum_proficiency": "Beginner",
        "preferred_languages": languages,
        "available_days": availability.get("days", []),
        "available_time_slots": availability.get("time_slots", []),
        "timezone": availability.get("timezone", "UTC"),
        "preferred_session_duration": availability.get("session_duration", "60 minutes"),
        "preferred_learning_formats": learning_prefs.get("formats", []),
        "maximum_group_size": 4,
        "matching_enabled": True,
        "created_at": now,
        "updated_at": now,
    }


def serialize_preferences(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "user_id": str(doc["user_id"]),
        "preferred_exchange_modes": doc.get("preferred_exchange_modes", ["direct", "circular"]),
        "minimum_proficiency": doc.get("minimum_proficiency", "Beginner"),
        "preferred_languages": doc.get("preferred_languages", []),
        "available_days": doc.get("available_days", []),
        "available_time_slots": doc.get("available_time_slots", []),
        "timezone": doc.get("timezone", "UTC"),
        "preferred_session_duration": doc.get("preferred_session_duration", "60 minutes"),
        "preferred_learning_formats": doc.get("preferred_learning_formats", []),
        "maximum_group_size": int(doc.get("maximum_group_size", 4)),
        "matching_enabled": bool(doc.get("matching_enabled", True)),
        "updated_at": doc.get("updated_at"),
    }


def serialize_direct_match(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "match_id": str(doc["_id"]),
        "participant_ids": [str(uid) for uid in doc.get("participant_ids", [])],
        "participants": doc.get("participants", []),
        "offered_skill_id": str(doc["offered_skill_id"]) if doc.get("offered_skill_id") else None,
        "offered_skill_name": doc.get("offered_skill_name", ""),
        "requested_skill_id": str(doc["requested_skill_id"]) if doc.get("requested_skill_id") else None,
        "requested_skill_name": doc.get("requested_skill_name", ""),
        "compatibility_score": float(doc.get("compatibility_score", 0.0)),
        "score_breakdown": doc.get("score_breakdown", {}),
        "match_explanation": doc.get("match_explanation", []),
        "status": doc.get("status", "suggested"),
        "acceptance_status": doc.get("acceptance_status", {}),
        "created_at": doc.get("created_at"),
        "expires_at": doc.get("expires_at"),
    }


def serialize_circular_exchange(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "exchange_id": str(doc["_id"]),
        "participant_ids": [str(uid) for uid in doc.get("participant_ids", [])],
        "participants": doc.get("participants", []),
        "cycle_edges": doc.get("cycle_edges", []),
        "skill_assignments": doc.get("skill_assignments", []),
        "compatibility_score": float(doc.get("compatibility_score", 0.0)),
        "score_breakdown": doc.get("score_breakdown"),
        "match_explanation": doc.get("match_explanation", []),
        "status": doc.get("status", "suggested"),
        "acceptance_status": doc.get("acceptance_status", {}),
        "created_at": doc.get("created_at"),
        "expires_at": doc.get("expires_at"),
    }
