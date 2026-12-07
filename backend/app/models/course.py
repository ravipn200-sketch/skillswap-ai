import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid


def slugify_title(title: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", title.strip().lower())
    return re.sub(r"[\s_-]+", "-", cleaned).strip("-") or "course"


def build_course_document(
    instructor_id: str,
    instructor_name: str,
    title: str,
    slug: str,
    short_description: str,
    full_description: str,
    skill_id: str,
    skill_name: str,
    category: str,
    subcategory: str = "",
    thumbnail_url: Optional[str] = None,
    difficulty: str = "Beginner",
    language: str = "English",
    prerequisites: Optional[List[str]] = None,
    learning_outcomes: Optional[List[str]] = None,
    target_level: str = "Beginner",
    estimated_duration: str = "4 weeks",
    price: float = 0.0,
    currency: str = "USD",
    is_free: bool = True,
    sections: Optional[List[Dict[str, Any]]] = None,
    status: str = "draft",
    visibility: str = "public",
    creator_verified: bool = False,
    verification_method: str = "unverified",
    verified_certificate_id: Optional[str] = None,
) -> Dict[str, Any]:
    now = datetime.now(timezone.utc)
    return {
        "instructor_id": parse_uuid(instructor_id),
        "instructor_name": instructor_name,
        "title": title.strip(),
        "slug": slug,
        "short_description": short_description.strip(),
        "full_description": full_description.strip(),
        "thumbnail_url": thumbnail_url,
        "skill_id": parse_uuid(skill_id),
        "skill_name": skill_name,
        "category": category,
        "subcategory": subcategory.strip(),
        "difficulty": difficulty,
        "language": language.strip(),
        "prerequisites": prerequisites or [],
        "learning_outcomes": learning_outcomes or [],
        "target_level": target_level,
        "estimated_duration": estimated_duration.strip(),
        "price": 0.0 if is_free else float(price),
        "currency": currency,
        "is_free": is_free,
        "sections": sections or [],
        "status": status,
        "visibility": visibility,
        "creator_verified": creator_verified,
        "verification_method": verification_method,
        "verified_certificate_id": verified_certificate_id,
        "visibility": visibility,
        "published_at": now if status == "published" else None,
        "created_at": now,
        "updated_at": now,
    }


def _count_lessons(sections: List[Dict[str, Any]]) -> int:
    return sum(len(sec.get("lessons", [])) for sec in sections)


def serialize_course(
    doc: Dict[str, Any],
    enrollment_count: int = 0,
    average_rating: Optional[float] = None,
    review_count: int = 0,
    is_saved: bool = False,
    is_enrolled: bool = False,
) -> Dict[str, Any]:
    sections = doc.get("sections", [])
    return {
        "course_id": str(doc["_id"]),
        "instructor_id": str(doc["instructor_id"]),
        "instructor_name": doc.get("instructor_name", "Instructor"),
        "title": doc.get("title", ""),
        "slug": doc.get("slug", ""),
        "short_description": doc.get("short_description", ""),
        "full_description": doc.get("full_description", ""),
        "thumbnail_url": doc.get("thumbnail_url"),
        "skill_id": str(doc["skill_id"]),
        "skill_name": doc.get("skill_name", ""),
        "category": doc.get("category", ""),
        "subcategory": doc.get("subcategory", ""),
        "difficulty": doc.get("difficulty", "Beginner"),
        "language": doc.get("language", "English"),
        "prerequisites": doc.get("prerequisites", []),
        "learning_outcomes": doc.get("learning_outcomes", []),
        "target_level": doc.get("target_level", "Beginner"),
        "estimated_duration": doc.get("estimated_duration", "4 weeks"),
        "price": float(doc.get("price", 0.0)),
        "currency": doc.get("currency", "USD"),
        "is_free": bool(doc.get("is_free", True)),
        "lesson_count": _count_lessons(sections),
        "status": doc.get("status", "draft"),
        "visibility": doc.get("visibility", "public"),
        "enrollment_count": enrollment_count,
        "average_rating": average_rating,
        "review_count": review_count,
        "is_saved": is_saved,
        "is_enrolled": is_enrolled,
        "creator_verified": bool(doc.get("creator_verified", False)),
        "verification_method": doc.get("verification_method", "unverified"),
        "verified_certificate_id": doc.get("verified_certificate_id"),
        "published_at": doc.get("published_at"),
        "created_at": doc.get("created_at"),
        "updated_at": doc.get("updated_at"),
    }


def serialize_enrollment(doc: Dict[str, Any], course: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return {
        "enrollment_id": str(doc["_id"]),
        "user_id": str(doc["user_id"]),
        "course_id": str(doc["course_id"]),
        "course_title": course.get("title", "") if course else doc.get("course_title", ""),
        "instructor_name": course.get("instructor_name", "") if course else doc.get("instructor_name", ""),
        "thumbnail_url": course.get("thumbnail_url") if course else doc.get("thumbnail_url"),
        "enrolled_at": doc.get("enrolled_at"),
        "status": doc.get("status", "active"),
        "completed_lessons": doc.get("completed_lessons", []),
        "total_lessons": int(doc.get("total_lessons", 0)),
        "progress_percentage": int(doc.get("progress_percentage", 0)),
        "last_accessed_at": doc.get("last_accessed_at"),
        "completed_at": doc.get("completed_at"),
    }
