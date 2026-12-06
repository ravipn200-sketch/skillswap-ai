from datetime import datetime, timezone
from typing import Any, Dict, Optional


def build_user_document(
    full_name: str,
    email: str,
    password_hash: str,
    role: str = "learner",
    profile_image: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a new user document ready for MongoDB insertion."""
    now = datetime.now(timezone.utc)
    return {
        "full_name": full_name.strip(),
        "email": email.strip().lower(),
        "password_hash": password_hash,
        "role": role,
        "account_status": "active",
        "is_verified": False,
        "profile_image": profile_image,
        "created_at": now,
        "updated_at": now,
    }


def serialize_user(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a MongoDB user document into an API-safe dictionary without password_hash."""
    return {
        "id": str(doc["_id"]),
        "full_name": doc.get("full_name", ""),
        "email": doc.get("email", ""),
        "role": doc.get("role", "learner"),
        "account_status": doc.get("account_status", "active"),
        "is_verified": doc.get("is_verified", False),
        "profile_image": doc.get("profile_image"),
        "created_at": doc.get("created_at"),
        "updated_at": doc.get("updated_at"),
    }
