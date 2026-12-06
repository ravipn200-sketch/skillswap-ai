from uuid import UUID
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.exceptions import AppException
from app.models.skill import normalize_skill_name
from app.schemas.community_schemas import (
    LearningSessionCreateRequest,
    LearningSessionUpdateRequest,
    MentorProfileUpdate,
    MentorshipRequestCreate,
)
from app.services.database_service import DatabaseService
from app.services.notification_service import create_notification
from app.services.profile_service import get_or_create_profile


def _oid(raw: str, label: str = "ID") -> UUID:
    if not is_valid_uuid(raw):
        raise AppException(
            f"Invalid {label} format.",
            status.HTTP_400_BAD_REQUEST,
            f"INVALID_{label.upper().replace(' ', '_')}",
        )
    return parse_uuid(raw)


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 200) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


def _serialize_mentor_profile(
    doc: Dict[str, Any],
    user_doc: Optional[Dict[str, Any]] = None,
    profile_doc: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    return {
        "user_id": str(doc["user_id"]),
        "full_name": (
            (profile_doc or {}).get("full_name")
            or (user_doc or {}).get("full_name")
            or "Mentor"
        ),
        "profile_image": (profile_doc or {}).get("profile_image"),
        "biography": (profile_doc or {}).get("biography", ""),
        "is_active": bool(doc.get("is_active", False)),
        "skills_mentored": doc.get("skills_mentored", []),
        "max_mentees": int(doc.get("max_mentees", 5)),
        "preferred_session_duration": doc.get("preferred_session_duration", "60 minutes"),
        "available_days": doc.get("available_days", []),
        "available_time_slots": doc.get("available_time_slots", []),
        "timezone": doc.get("timezone", "UTC"),
        "mentorship_formats": doc.get("mentorship_formats", []),
        "description": doc.get("description", ""),
        "updated_at": doc.get("updated_at"),
    }


async def get_or_create_mentor_profile(user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    doc = await db.mentorship_profiles.find_one({"user_id": u_oid})
    prof = await get_or_create_profile(user)
    if not doc:
        now = datetime.now(timezone.utc)
        doc = {
            "user_id": u_oid,
            "is_active": False,
            "skills_mentored": [s.get("skill_name", "") for s in prof.get("teaching_skills", [])],
            "max_mentees": 5,
            "preferred_session_duration": (prof.get("availability") or {}).get("session_duration", "60 minutes"),
            "available_days": (prof.get("availability") or {}).get("days", []),
            "available_time_slots": (prof.get("availability") or {}).get("time_slots", []),
            "timezone": (prof.get("availability") or {}).get("timezone", "UTC"),
            "mentorship_formats": (prof.get("learning_preferences") or {}).get("formats", []),
            "description": "",
            "created_at": now,
            "updated_at": now,
        }
        res = await db.mentorship_profiles.insert_one(doc)
        doc["_id"] = res.inserted_id
    return _serialize_mentor_profile(doc, user_doc=user, profile_doc=prof)


async def update_mentor_profile(
    payload: MentorProfileUpdate,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    await get_or_create_mentor_profile(user)
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    updates = payload.model_dump(exclude_unset=True)
    updates["updated_at"] = datetime.now(timezone.utc)
    await db.mentorship_profiles.update_one({"user_id": u_oid}, {"$set": updates})
    doc = await db.mentorship_profiles.find_one({"user_id": u_oid})
    prof = await get_or_create_profile(user)
    return _serialize_mentor_profile(doc, user_doc=user, profile_doc=prof)


async def list_mentors(
    skill: Optional[str] = None,
    language: Optional[str] = None,
    day: Optional[str] = None,
) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.mentorship_profiles, {"is_active": True}, limit=200)
    results: List[Dict[str, Any]] = []

    for doc in docs:
        if skill:
            norm = normalize_skill_name(skill)
            if not any(norm in normalize_skill_name(s) for s in doc.get("skills_mentored", [])):
                continue
        if day and day.lower() not in [d.lower() for d in doc.get("available_days", [])]:
            continue

        u_doc = await db.users.find_one({"_id": doc["user_id"]})
        p_doc = await db.profiles.find_one({"user_id": doc["user_id"]})
        if language:
            langs = [l.get("language", "").lower() for l in (p_doc or {}).get("languages", [])]
            if language.lower() not in langs:
                continue
        results.append(_serialize_mentor_profile(doc, user_doc=u_doc, profile_doc=p_doc))
    return results


async def create_mentorship_request(
    payload: MentorshipRequestCreate,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    mentor_oid = _oid(payload.mentor_id, "mentor ID")
    learner_oid = parse_uuid(user["id"])

    if str(mentor_oid) == user["id"]:
        raise AppException("You cannot request mentorship from yourself.", status.HTTP_400_BAD_REQUEST, "SELF_MENTORSHIP")

    mentor_prof = await db.mentorship_profiles.find_one({"user_id": mentor_oid, "is_active": True})
    if not mentor_prof:
        raise AppException("Mentor profile not found or inactive.", status.HTTP_404_NOT_FOUND, "MENTOR_NOT_FOUND")

    # Block check
    blocked = await db.user_blocks.find_one({"blocker_id": mentor_oid, "blocked_id": learner_oid})
    if blocked:
        raise AppException("Cannot send request to this user.", status.HTTP_403_FORBIDDEN, "BLOCKED")

    existing = await db.mentorship_requests.find_one(
        {"mentor_id": mentor_oid, "learner_id": learner_oid, "status": "pending"}
    )
    if existing:
        raise AppException("You already have a pending request with this mentor.", status.HTTP_409_CONFLICT, "DUPLICATE_REQUEST")

    now = datetime.now(timezone.utc)
    doc = {
        "mentor_id": mentor_oid,
        "learner_id": learner_oid,
        "learner_name": user.get("full_name", "Learner"),
        "skill_name": payload.skill_name.strip(),
        "message": payload.message.strip(),
        "status": "pending",
        "created_at": now,
        "updated_at": now,
    }
    res = await db.mentorship_requests.insert_one(doc)
    await create_notification(
        user_id=mentor_oid,
        notification_type="mentorship_request",
        title="New Mentorship Request",
        message=f"{user.get('full_name', 'A learner')} requested mentorship in {payload.skill_name}.",
        link="/dashboard/mentorship",
    )
    return {
        "request_id": str(res.inserted_id),
        "mentor_id": str(mentor_oid),
        "learner_id": user["id"],
        "learner_name": doc["learner_name"],
        "skill_name": doc["skill_name"],
        "message": doc["message"],
        "status": "pending",
        "created_at": now,
    }


async def list_mentorship_requests(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    all_reqs = await _find_all(db.mentorship_requests, {}, limit=300)
    mine = [r for r in all_reqs if r["mentor_id"] == u_oid or r["learner_id"] == u_oid]
    return [
        {
            "request_id": str(r["_id"]),
            "mentor_id": str(r["mentor_id"]),
            "learner_id": str(r["learner_id"]),
            "learner_name": r.get("learner_name", "Learner"),
            "skill_name": r.get("skill_name", ""),
            "message": r.get("message", ""),
            "status": r.get("status", "pending"),
            "created_at": r["created_at"],
        }
        for r in mine
    ]


async def respond_mentorship_request(
    request_id: str,
    decision: str,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    r_oid = _oid(request_id, "request ID")
    req = await db.mentorship_requests.find_one({"_id": r_oid})
    if not req:
        raise AppException("Mentorship request not found.", status.HTTP_404_NOT_FOUND, "REQUEST_NOT_FOUND")
    if str(req["mentor_id"]) != user["id"]:
        raise AppException("Only the requested mentor can respond.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    now = datetime.now(timezone.utc)
    next_status = "accepted" if decision == "accept" else "rejected"
    await db.mentorship_requests.update_one(
        {"_id": r_oid},
        {"$set": {"status": next_status, "updated_at": now}},
    )

    if next_status == "accepted":
        await db.mentorship_relationships.insert_one(
            {
                "mentor_id": req["mentor_id"],
                "learner_id": req["learner_id"],
                "mentor_name": user.get("full_name", "Mentor"),
                "learner_name": req.get("learner_name", "Learner"),
                "skill_name": req.get("skill_name", ""),
                "status": "active",
                "created_at": now,
            }
        )

    await create_notification(
        user_id=req["learner_id"],
        notification_type="mentorship_update",
        title=f"Mentorship Request {next_status.title()}",
        message=f"Your mentorship request for {req.get('skill_name', '')} was {next_status}.",
        link="/dashboard/mentorship",
    )

    return {
        "request_id": str(r_oid),
        "status": next_status,
        "updated_at": now,
    }


async def list_mentorship_relationships(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    all_rels = await _find_all(db.mentorship_relationships, {}, limit=200)
    mine = [r for r in all_rels if r["mentor_id"] == u_oid or r["learner_id"] == u_oid]
    return [
        {
            "relationship_id": str(r["_id"]),
            "mentor_id": str(r["mentor_id"]),
            "learner_id": str(r["learner_id"]),
            "mentor_name": r.get("mentor_name", "Mentor"),
            "learner_name": r.get("learner_name", "Learner"),
            "skill_name": r.get("skill_name", ""),
            "status": r.get("status", "active"),
            "created_at": r["created_at"],
        }
        for r in mine
    ]


# --- Shared Learning Session Scheduling ---
def _serialize_session(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "session_id": str(doc["_id"]),
        "organizer_id": str(doc["organizer_id"]),
        "participant_ids": [str(p) for p in doc.get("participant_ids", [])],
        "title": doc["title"],
        "description": doc.get("description", ""),
        "session_type": doc.get("session_type", "mentorship"),
        "scheduled_start": doc["scheduled_start"],
        "scheduled_end": doc["scheduled_end"],
        "timezone": doc.get("timezone", "UTC"),
        "meeting_url": doc.get("meeting_url"),
        "status": doc.get("status", "scheduled"),
        "created_at": doc["created_at"],
    }


async def create_learning_session(
    payload: LearningSessionCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    org_oid = parse_uuid(user["id"])
    p_oids = [org_oid]
    for raw_pid in payload.participant_ids:
        p_oid = _oid(raw_pid, "participant ID")
        if p_oid not in p_oids:
            p_oids.append(p_oid)

    now = datetime.now(timezone.utc)
    doc = {
        "organizer_id": org_oid,
        "participant_ids": p_oids,
        "title": payload.title.strip(),
        "description": payload.description.strip(),
        "session_type": payload.session_type,
        "scheduled_start": payload.scheduled_start,
        "scheduled_end": payload.scheduled_end,
        "timezone": payload.timezone,
        "meeting_url": payload.meeting_url,
        "status": "scheduled",
        "created_at": now,
    }
    res = await db.learning_sessions.insert_one(doc)
    doc["_id"] = res.inserted_id

    for p_oid in p_oids:
        if p_oid != org_oid:
            await create_notification(
                user_id=p_oid,
                notification_type="session_invitation",
                title="New Session Invitation",
                message=f"You were invited to '{doc['title']}'.",
                link="/dashboard/sessions",
            )
    return _serialize_session(doc)


async def list_learning_sessions(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    all_sess = await _find_all(db.learning_sessions, {}, limit=200)
    mine = [s for s in all_sess if u_oid in s.get("participant_ids", [])]
    mine.sort(key=lambda s: s["created_at"].timestamp(), reverse=True)
    return [_serialize_session(s) for s in mine]


async def get_learning_session(session_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    s_oid = _oid(session_id, "session ID")
    doc = await db.learning_sessions.find_one({"_id": s_oid})
    if not doc:
        raise AppException("Session not found.", status.HTTP_404_NOT_FOUND, "SESSION_NOT_FOUND")
    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
    return _serialize_session(doc)


async def update_or_cancel_learning_session(
    session_id: str,
    payload: Optional[LearningSessionUpdateRequest],
    cancel: bool,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    s_oid = _oid(session_id, "session ID")
    doc = await db.learning_sessions.find_one({"_id": s_oid})
    if not doc:
        raise AppException("Session not found.", status.HTTP_404_NOT_FOUND, "SESSION_NOT_FOUND")
    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException("Only session participants can modify this session.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    if cancel:
        updates = {"status": "cancelled"}
    else:
        if str(doc["organizer_id"]) != user["id"]:
            raise AppException("Only the organizer can edit session details.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
        updates = payload.model_dump(exclude_unset=True) if payload else {}

    await db.learning_sessions.update_one({"_id": s_oid}, {"$set": updates})
    updated = await db.learning_sessions.find_one({"_id": s_oid})
    return _serialize_session(updated)
