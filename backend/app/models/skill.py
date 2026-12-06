import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def normalize_skill_name(name: str) -> str:
    """Normalize a skill name for case-insensitive duplicate detection."""
    collapsed = re.sub(r"\s+", " ", name.strip())
    return collapsed.lower()


def build_skill_document(
    name: str,
    description: str,
    category: str,
    subcategory: str = "",
    tags: Optional[List[str]] = None,
    difficulty_level: str = "Beginner",
    supported_proficiency_levels: Optional[List[str]] = None,
    prerequisites: Optional[List[str]] = None,
    learning_outcomes: Optional[List[str]] = None,
    created_by: Optional[str] = None,
    is_custom: bool = False,
    is_verified: bool = True,
    moderation_status: str = "approved",
) -> Dict[str, Any]:
    """Create a skill catalog document ready for MongoDB insertion."""
    now = datetime.now(timezone.utc)
    cleaned_name = re.sub(r"\s+", " ", name.strip())
    return {
        "name": cleaned_name,
        "normalized_name": normalize_skill_name(cleaned_name),
        "description": description.strip(),
        "category": category.strip(),
        "subcategory": subcategory.strip(),
        "tags": [t.strip().lower() for t in (tags or []) if t.strip()],
        "difficulty_level": difficulty_level,
        "supported_proficiency_levels": supported_proficiency_levels
        or ["Beginner", "Intermediate", "Advanced", "Expert"],
        "prerequisites": prerequisites or [],
        "learning_outcomes": learning_outcomes or [],
        "created_by": created_by,
        "is_custom": is_custom,
        "is_verified": is_verified,
        "moderation_status": moderation_status,
        "created_at": now,
        "updated_at": now,
    }


def serialize_skill(
    doc: Dict[str, Any],
    learner_count: int = 0,
    teacher_count: int = 0,
    is_saved: bool = False,
) -> Dict[str, Any]:
    """Convert a MongoDB skill document into a public API-safe dictionary."""
    return {
        "skill_id": str(doc["_id"]),
        "name": doc.get("name", ""),
        "normalized_name": doc.get("normalized_name", ""),
        "description": doc.get("description", ""),
        "category": doc.get("category", "Other & Custom Skills"),
        "subcategory": doc.get("subcategory", ""),
        "tags": doc.get("tags", []),
        "difficulty_level": doc.get("difficulty_level", "Beginner"),
        "supported_proficiency_levels": doc.get(
            "supported_proficiency_levels",
            ["Beginner", "Intermediate", "Advanced", "Expert"],
        ),
        "prerequisites": doc.get("prerequisites", []),
        "learning_outcomes": doc.get("learning_outcomes", []),
        "is_custom": bool(doc.get("is_custom", False)),
        "is_verified": bool(doc.get("is_verified", True)),
        "moderation_status": doc.get("moderation_status", "approved"),
        "learner_count": learner_count,
        "teacher_count": teacher_count,
        "is_saved": is_saved,
        "created_at": doc.get("created_at"),
        "updated_at": doc.get("updated_at"),
    }
