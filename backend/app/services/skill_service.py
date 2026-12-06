from uuid import UUID
import math
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set

from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status
from app.db.repositories import DuplicateRecordError

from app.core.exceptions import AppException
from app.models.skill import build_skill_document, normalize_skill_name, serialize_skill
from app.schemas.skill import (
    AddToLearningRequest,
    AddToTeachingRequest,
    CustomSkillCreateRequest,
)
from app.services.database_service import DatabaseService
from app.services.profile_service import get_or_create_profile
from app.services.skill_seed import CATEGORY_METADATA, SEED_SKILLS


async def _find_all(collection: Any, query: Dict[str, Any], limit: int = 500) -> List[Dict[str, Any]]:
    cursor = collection.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


async def ensure_seeded_skills() -> None:
    """Idempotently seed the universal skill catalog if the skills collection is empty."""
    db = DatabaseService.get_db()
    existing = await _find_all(db.skills, {}, limit=1)
    if existing:
        return

    for item in SEED_SKILLS:
        doc = build_skill_document(
            name=item["name"],
            description=item["description"],
            category=item["category"],
            subcategory=item.get("subcategory", ""),
            tags=item.get("tags", []),
            difficulty_level=item.get("difficulty_level", "Beginner"),
            prerequisites=item.get("prerequisites", []),
            learning_outcomes=item.get("learning_outcomes", []),
            is_custom=False,
            is_verified=True,
            moderation_status="approved",
        )
        await db.skills.update_one(
            {"normalized_name": doc["normalized_name"]},
            {"$setOnInsert": doc},
            upsert=True,
        )


def _validate_object_id(raw_id: str) -> UUID:
    if not is_valid_uuid(raw_id):
        raise AppException(
            message="Invalid skill ID format.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_SKILL_ID",
        )
    return parse_uuid(raw_id)


async def _get_saved_skill_ids(user_id: Optional[str]) -> Set[str]:
    if not user_id or not is_valid_uuid(user_id):
        return set()
    db = DatabaseService.get_db()
    docs = await _find_all(db.saved_skills, {"user_id": parse_uuid(user_id)}, limit=500)
    return {str(d["skill_id"]) for d in docs}


async def _get_engagement_counts() -> Dict[str, Dict[str, int]]:
    """Aggregate real learner and teacher counts per normalized skill name from profiles."""
    db = DatabaseService.get_db()
    profiles = await _find_all(db.profiles, {}, limit=1000)
    learners: Dict[str, int] = {}
    teachers: Dict[str, int] = {}

    for prof in profiles:
        for goal in prof.get("learning_goals", []):
            key = normalize_skill_name(goal.get("skill_name", ""))
            if key:
                learners[key] = learners.get(key, 0) + 1
        for skill in prof.get("teaching_skills", []):
            key = normalize_skill_name(skill.get("skill_name", ""))
            if key:
                teachers[key] = teachers.get(key, 0) + 1

    return {"learners": learners, "teachers": teachers}


def _matches_filters(
    doc: Dict[str, Any],
    query: str = "",
    category: Optional[str] = None,
    difficulty_level: Optional[str] = None,
    proficiency_level: Optional[str] = None,
    is_verified: Optional[bool] = None,
    is_custom: Optional[bool] = None,
) -> bool:
    if category and doc.get("category", "").lower() != category.strip().lower():
        return False
    if difficulty_level and doc.get("difficulty_level", "").lower() != difficulty_level.strip().lower():
        return False
    if proficiency_level:
        levels = [lvl.lower() for lvl in doc.get("supported_proficiency_levels", [])]
        if proficiency_level.strip().lower() not in levels:
            return False
    if is_verified is not None and bool(doc.get("is_verified", True)) != is_verified:
        return False
    if is_custom is not None and bool(doc.get("is_custom", False)) != is_custom:
        return False

    q = query.strip().lower()
    if q:
        haystack = " ".join(
            [
                doc.get("name", ""),
                doc.get("description", ""),
                doc.get("category", ""),
                doc.get("subcategory", ""),
                " ".join(doc.get("tags", [])),
            ]
        ).lower()
        if q not in haystack:
            return False
    return True


def _relevance_score(doc: Dict[str, Any], query: str) -> int:
    q = query.strip().lower()
    if not q:
        return 0
    name = doc.get("name", "").lower()
    if name == q:
        return 4
    if name.startswith(q):
        return 3
    if q in name:
        return 2
    if any(q in t for t in doc.get("tags", [])):
        return 1
    return 0


async def list_or_search_skills(
    q: str = "",
    category: Optional[str] = None,
    difficulty_level: Optional[str] = None,
    proficiency_level: Optional[str] = None,
    is_verified: Optional[bool] = None,
    is_custom: Optional[bool] = None,
    sort: str = "relevance",
    page: int = 1,
    limit: int = 12,
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Query, filter, sort, and paginate skills from the MongoDB catalog."""
    await ensure_seeded_skills()
    db = DatabaseService.get_db()
    all_docs = await _find_all(db.skills, {}, limit=1000)

    filtered = [
        doc
        for doc in all_docs
        if _matches_filters(
            doc,
            query=q,
            category=category,
            difficulty_level=difficulty_level,
            proficiency_level=proficiency_level,
            is_verified=is_verified,
            is_custom=is_custom,
        )
    ]

    counts = await _get_engagement_counts()
    saved_ids = await _get_saved_skill_ids(user_id)

    def _epoch(dt: Any) -> float:
        if isinstance(dt, datetime):
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.timestamp()
        return 0.0

    if sort == "newest":
        filtered.sort(key=lambda d: _epoch(d.get("created_at")), reverse=True)
    elif sort == "popularity":
        filtered.sort(
            key=lambda d: (
                counts["learners"].get(d.get("normalized_name", ""), 0)
                + counts["teachers"].get(d.get("normalized_name", ""), 0),
                _epoch(d.get("created_at")),
            ),
            reverse=True,
        )
    else:
        filtered.sort(
            key=lambda d: (
                _relevance_score(d, q),
                counts["learners"].get(d.get("normalized_name", ""), 0),
                _epoch(d.get("created_at")),
            ),
            reverse=True,
        )

    total = len(filtered)
    safe_limit = max(1, min(50, limit))
    total_pages = max(1, math.ceil(total / safe_limit)) if total > 0 else 1
    safe_page = max(1, min(page, total_pages))
    start = (safe_page - 1) * safe_limit
    page_docs = filtered[start : start + safe_limit]

    items = [
        serialize_skill(
            doc,
            learner_count=counts["learners"].get(doc.get("normalized_name", ""), 0),
            teacher_count=counts["teachers"].get(doc.get("normalized_name", ""), 0),
            is_saved=str(doc["_id"]) in saved_ids,
        )
        for doc in page_docs
    ]

    return {
        "items": items,
        "total": total,
        "page": safe_page,
        "limit": safe_limit,
        "total_pages": total_pages,
    }


async def get_categories_with_counts() -> List[Dict[str, Any]]:
    """Return the 12 universal skill categories with actual catalog counts."""
    await ensure_seeded_skills()
    db = DatabaseService.get_db()
    docs = await _find_all(db.skills, {}, limit=1000)

    cat_counts: Dict[str, int] = {}
    for doc in docs:
        cat = doc.get("category", "Other & Custom Skills")
        cat_counts[cat] = cat_counts.get(cat, 0) + 1

    return [
        {
            "name": meta["name"],
            "slug": meta["slug"],
            "description": meta["description"],
            "skill_count": cat_counts.get(meta["name"], 0),
        }
        for meta in CATEGORY_METADATA
    ]


async def get_skill_by_id(skill_id: str, user_id: Optional[str] = None) -> Dict[str, Any]:
    """Fetch a single skill by UUID with real engagement counts."""
    await ensure_seeded_skills()
    oid = _validate_object_id(skill_id)
    db = DatabaseService.get_db()
    doc = await db.skills.find_one({"_id": oid})
    if not doc:
        raise AppException(
            message="Skill not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="SKILL_NOT_FOUND",
        )

    counts = await _get_engagement_counts()
    saved_ids = await _get_saved_skill_ids(user_id)
    norm = doc.get("normalized_name", "")
    return serialize_skill(
        doc,
        learner_count=counts["learners"].get(norm, 0),
        teacher_count=counts["teachers"].get(norm, 0),
        is_saved=str(doc["_id"]) in saved_ids,
    )


async def get_related_skills(skill_id: str, limit: int = 4, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
    """Return related skills in the same category or with overlapping tags."""
    await ensure_seeded_skills()
    oid = _validate_object_id(skill_id)
    db = DatabaseService.get_db()
    target = await db.skills.find_one({"_id": oid})
    if not target:
        raise AppException(
            message="Skill not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="SKILL_NOT_FOUND",
        )

    all_docs = await _find_all(db.skills, {}, limit=500)
    target_tags = set(target.get("tags", []))
    target_cat = target.get("category", "")

    candidates = [d for d in all_docs if str(d["_id"]) != str(oid)]
    candidates.sort(
        key=lambda d: (
            1 if d.get("category") == target_cat else 0,
            len(target_tags.intersection(set(d.get("tags", [])))),
        ),
        reverse=True,
    )

    counts = await _get_engagement_counts()
    saved_ids = await _get_saved_skill_ids(user_id)
    return [
        serialize_skill(
            doc,
            learner_count=counts["learners"].get(doc.get("normalized_name", ""), 0),
            teacher_count=counts["teachers"].get(doc.get("normalized_name", ""), 0),
            is_saved=str(doc["_id"]) in saved_ids,
        )
        for doc in candidates[:limit]
    ]


async def create_custom_skill(payload: CustomSkillCreateRequest, user: Dict[str, Any]) -> Dict[str, Any]:
    """Create a user-submitted custom skill with duplicate detection and moderation status."""
    await ensure_seeded_skills()
    db = DatabaseService.get_db()
    norm = normalize_skill_name(payload.name)

    existing = await db.skills.find_one({"normalized_name": norm})
    if existing:
        raise AppException(
            message=f"'{existing['name']}' already exists in the skill catalog.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="SKILL_ALREADY_EXISTS",
            details={"existing_skill": serialize_skill(existing)},
        )

    doc = build_skill_document(
        name=payload.name,
        description=payload.description,
        category=payload.category,
        subcategory=payload.subcategory,
        tags=payload.tags,
        difficulty_level=payload.difficulty_level,
        created_by=user["id"],
        is_custom=True,
        is_verified=False,
        moderation_status="pending_review",
    )

    try:
        res = await db.skills.insert_one(doc)
    except DuplicateRecordError as exc:
        raise AppException(
            message="This skill already exists in the catalog.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="SKILL_ALREADY_EXISTS",
        ) from exc

    doc["_id"] = res.inserted_id
    return serialize_skill(doc)


async def get_saved_skills(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Return all skills saved by the authenticated user."""
    await ensure_seeded_skills()
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])
    saved_docs = await _find_all(db.saved_skills, {"user_id": user_oid}, limit=200)
    if not saved_docs:
        return []

    counts = await _get_engagement_counts()
    results: List[Dict[str, Any]] = []
    for entry in saved_docs:
        skill_doc = await db.skills.find_one({"_id": entry["skill_id"]})
        if skill_doc:
            norm = skill_doc.get("normalized_name", "")
            results.append(
                serialize_skill(
                    skill_doc,
                    learner_count=counts["learners"].get(norm, 0),
                    teacher_count=counts["teachers"].get(norm, 0),
                    is_saved=True,
                )
            )
    return results


async def save_skill_for_user(skill_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    """Save a skill to the authenticated user's saved_skills collection."""
    skill_oid = _validate_object_id(skill_id)
    db = DatabaseService.get_db()
    skill_doc = await db.skills.find_one({"_id": skill_oid})
    if not skill_doc:
        raise AppException(
            message="Skill not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="SKILL_NOT_FOUND",
        )

    user_oid = parse_uuid(user["id"])
    await db.saved_skills.update_one(
        {"user_id": user_oid, "skill_id": skill_oid},
        {
            "$setOnInsert": {
                "user_id": user_oid,
                "skill_id": skill_oid,
                "saved_at": datetime.now(timezone.utc),
            }
        },
        upsert=True,
    )
    return serialize_skill(skill_doc, is_saved=True)


async def remove_saved_skill_for_user(skill_id: str, user: Dict[str, Any]) -> None:
    """Remove a saved skill belonging strictly to the authenticated user."""
    skill_oid = _validate_object_id(skill_id)
    db = DatabaseService.get_db()
    await db.saved_skills.delete_many(
        {"user_id": parse_uuid(user["id"]), "skill_id": skill_oid}
    )


async def add_skill_to_learning_goals(
    skill_id: str,
    payload: AddToLearningRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    """Append a catalog skill to the authenticated user's learning_goals without duplicates."""
    skill = await get_skill_by_id(skill_id, user_id=user["id"])
    profile = await get_or_create_profile(user)
    existing_goals = list(profile.get("learning_goals", []))

    target_norm = normalize_skill_name(skill["name"])
    if any(normalize_skill_name(g.get("skill_name", "")) == target_norm for g in existing_goals):
        raise AppException(
            message=f"'{skill['name']}' is already in your learning goals.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="DUPLICATE_LEARNING_GOAL",
        )

    new_goal = {
        "skill_name": skill["name"],
        "current_proficiency": payload.current_proficiency,
        "target_proficiency": payload.target_proficiency,
        "priority": payload.priority,
        "description": payload.description or skill["description"],
        "preferred_duration": payload.preferred_duration,
    }
    existing_goals.append(new_goal)

    db = DatabaseService.get_db()
    await db.profiles.update_one(
        {"user_id": parse_uuid(user["id"])},
        {
            "$set": {
                "learning_goals": existing_goals,
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    return await get_or_create_profile(user)


async def add_skill_to_teaching_skills(
    skill_id: str,
    payload: AddToTeachingRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    """Append a catalog skill to the authenticated user's teaching_skills without duplicates."""
    skill = await get_skill_by_id(skill_id, user_id=user["id"])
    profile = await get_or_create_profile(user)
    existing_teaching = list(profile.get("teaching_skills", []))

    target_norm = normalize_skill_name(skill["name"])
    if any(normalize_skill_name(t.get("skill_name", "")) == target_norm for t in existing_teaching):
        raise AppException(
            message=f"'{skill['name']}' is already in your teaching skills.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="DUPLICATE_TEACHING_SKILL",
        )

    new_skill = {
        "skill_name": skill["name"],
        "category": skill["category"],
        "description": payload.description or skill["description"],
        "proficiency_level": payload.proficiency_level,
        "teaching_experience": payload.teaching_experience,
        "willing_to_teach_levels": payload.willing_to_teach_levels,
    }
    existing_teaching.append(new_skill)

    db = DatabaseService.get_db()
    await db.profiles.update_one(
        {"user_id": parse_uuid(user["id"])},
        {
            "$set": {
                "teaching_skills": existing_teaching,
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    return await get_or_create_profile(user)
