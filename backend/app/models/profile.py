from datetime import datetime, timezone
from typing import Any, Dict, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid


def build_profile_document(
    user_id: str,
    full_name: str = "",
    profile_image: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a default student profile document associated with an authenticated user."""
    now = datetime.now(timezone.utc)
    return {
        "user_id": parse_uuid(user_id),
        "full_name": full_name.strip(),
        "biography": "",
        "profile_image": profile_image,
        "country": "",
        "city": "",
        "education": "",
        "profession": "",
        "interests": [],
        "teaching_skills": [],
        "learning_goals": [],
        "languages": [],
        "availability": {
            "days": [],
            "time_slots": [],
            "timezone": "UTC",
            "weekly_hours": 5,
            "session_duration": "60 minutes",
        },
        "learning_preferences": {
            "formats": [],
            "experience_preference": "",
            "preferred_session_duration": "60 minutes",
            "learning_goals_summary": "",
        },
        "current_step": 1,
        "onboarding_completed": False,
        "created_at": now,
        "updated_at": now,
    }


def serialize_profile(doc: Dict[str, Any], user: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Convert a MongoDB profile document into an API-safe dictionary."""
    full_name = doc.get("full_name") or (user.get("full_name") if user else "")
    profile_image = doc.get("profile_image")
    if profile_image is None and user:
        profile_image = user.get("profile_image")

    return {
        "id": str(doc["_id"]),
        "user_id": str(doc["user_id"]),
        "full_name": full_name,
        "biography": doc.get("biography", ""),
        "profile_image": profile_image,
        "country": doc.get("country", ""),
        "city": doc.get("city", ""),
        "education": doc.get("education", ""),
        "profession": doc.get("profession", ""),
        "interests": doc.get("interests", []),
        "teaching_skills": doc.get("teaching_skills", []),
        "learning_goals": doc.get("learning_goals", []),
        "languages": doc.get("languages", []),
        "availability": doc.get("availability", {}),
        "learning_preferences": doc.get("learning_preferences", {}),
        "current_step": doc.get("current_step", 1),
        "onboarding_completed": doc.get("onboarding_completed", False),
        "created_at": doc.get("created_at"),
        "updated_at": doc.get("updated_at"),
    }
