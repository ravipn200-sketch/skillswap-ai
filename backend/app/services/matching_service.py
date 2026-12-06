from uuid import UUID
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.exceptions import AppException
from app.models.matching import (
    build_default_preferences,
    serialize_circular_exchange,
    serialize_direct_match,
    serialize_preferences,
)
from app.models.skill import normalize_skill_name
from app.schemas.matching_schemas import (
    CancelOrReportRequest,
    FeedbackCreateRequest,
    MatchPreferencesUpdate,
    SessionCreateRequest,
)
from app.services.compatibility_service import (
    availability_score,
    compute_direct_compatibility,
    find_reciprocal_skill_pair,
    format_score,
    language_score,
    reliability_score_from_feedback,
)
from app.services.cycle_detection import detect_circular_exchanges
from app.services.database_service import DatabaseService
from app.services.match_explanations import (
    build_alternative_suggestions,
    build_cycle_explanations,
    build_direct_explanations,
)
from app.services.profile_service import get_or_create_profile


def _oid(raw: str, label: str = "ID") -> UUID:
    if not is_valid_uuid(raw):
        raise AppException(
            message=f"Invalid {label} format.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=f"INVALID_{label.upper().replace(' ', '_')}",
        )
    return parse_uuid(raw)


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 200) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


async def get_or_create_preferences(user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    doc = await db.skill_match_preferences.find_one({"user_id": u_oid})
    if not doc:
        profile = await get_or_create_profile(user)
        doc = build_default_preferences(user["id"], profile=profile)
        res = await db.skill_match_preferences.insert_one(doc)
        doc["_id"] = res.inserted_id
    return serialize_preferences(doc)


async def update_preferences(
    user: Dict[str, Any],
    payload: MatchPreferencesUpdate,
) -> Dict[str, Any]:
    await get_or_create_preferences(user)
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    updates = payload.model_dump(exclude_unset=True)
    updates["updated_at"] = datetime.now(timezone.utc)
    await db.skill_match_preferences.update_one({"user_id": u_oid}, {"$set": updates})
    doc = await db.skill_match_preferences.find_one({"user_id": u_oid})
    return serialize_preferences(doc)


async def _load_candidate_pool(limit: int = 100) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    profiles = await _find_all(db.profiles, {}, limit=limit)
    candidates: List[Dict[str, Any]] = []

    for prof in profiles:
        uid = str(prof["user_id"])
        pref_doc = await db.skill_match_preferences.find_one({"user_id": prof["user_id"]})
        if pref_doc is None:
            pref = build_default_preferences(uid, profile=prof)
        else:
            pref = pref_doc

        if not pref.get("matching_enabled", True):
            continue

        user_doc = await db.users.find_one({"_id": prof["user_id"]})
        full_name = (
            prof.get("full_name")
            or (user_doc.get("full_name") if user_doc else "")
            or "SkillSwap Learner"
        )
        candidates.append(
            {
                "user_id": uid,
                "full_name": full_name,
                "profile": prof,
                "prefs": pref,
            }
        )
    return candidates


def _to_participant_summary(cand: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "user_id": cand["user_id"],
        "full_name": cand["full_name"],
        "teaching_skills": [
            s.get("skill_name", "")
            for s in cand["profile"].get("teaching_skills", [])
            if s.get("skill_name")
        ],
        "learning_goals": [
            g.get("skill_name", "")
            for g in cand["profile"].get("learning_goals", [])
            if g.get("skill_name")
        ],
        "languages": cand["prefs"].get("preferred_languages", []),
        "availability_days": cand["prefs"].get("available_days", []),
    }


async def _get_user_ratings(user_id: str) -> List[int]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.exchange_feedback, {"target_user_id": parse_uuid(user_id)}, limit=100)
    return [int(d["rating"]) for d in docs if "rating" in d]


async def _resolve_skill_id(skill_name: str) -> Optional[UUID]:
    db = DatabaseService.get_db()
    doc = await db.skills.find_one({"normalized_name": normalize_skill_name(skill_name)})
    return doc["_id"] if doc else None


async def discover_direct_matches(user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    my_profile = await get_or_create_profile(user)
    my_prefs = await get_or_create_preferences(user)

    if not my_prefs.get("matching_enabled", True):
        return {"matches": [], "alternatives": None}

    candidates = await _load_candidate_pool(limit=100)
    others = [c for c in candidates if c["user_id"] != user["id"]]

    results: List[Dict[str, Any]] = []
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=7)

    for partner in others:
        pair = find_reciprocal_skill_pair(
            my_profile,
            my_prefs,
            partner["profile"],
            partner["prefs"],
        )
        if not pair:
            continue

        ratings_b = await _get_user_ratings(partner["user_id"])
        score, breakdown, meta = compute_direct_compatibility(
            pair["score_ab"],
            pair["score_ba"],
            my_prefs,
            partner["prefs"],
            ratings_b,
        )
        if breakdown["availability_score"] == 0.0 or breakdown["language_score"] == 0.0:
            continue

        explanations = build_direct_explanations(
            pair["offered_skill_name"] if "offered_skill_name" in pair else pair["offered_by_a"],
            pair["requested_by_a"],
            partner["full_name"],
            meta,
            breakdown,
        )
        offered_id = await _resolve_skill_id(pair["offered_by_a"])
        requested_id = await _resolve_skill_id(pair["requested_by_a"])

        pair_ids_sorted = sorted([parse_uuid(user["id"]), parse_uuid(partner["user_id"])])
        existing = None
        for doc in await _find_all(db.match_recommendations, {}, limit=200):
            if sorted(doc.get("participant_ids", [])) == pair_ids_sorted and doc.get("status") in {
                "suggested",
                "requested",
                "active",
            }:
                existing = doc
                break

        participants_summary = [
            _to_participant_summary(
                {
                    "user_id": user["id"],
                    "full_name": user.get("full_name", "You"),
                    "profile": my_profile,
                    "prefs": my_prefs,
                }
            ),
            _to_participant_summary(partner),
        ]

        if existing:
            await db.match_recommendations.update_one(
                {"_id": existing["_id"]},
                {
                    "$set": {
                        "compatibility_score": score,
                        "score_breakdown": breakdown,
                        "match_explanation": explanations,
                        "participants": participants_summary,
                    }
                },
            )
            updated = await db.match_recommendations.find_one({"_id": existing["_id"]})
            results.append(serialize_direct_match(updated))
        else:
            new_doc = {
                "participant_ids": pair_ids_sorted,
                "participants": participants_summary,
                "offered_skill_id": offered_id,
                "offered_skill_name": pair["offered_by_a"],
                "requested_skill_id": requested_id,
                "requested_skill_name": pair["requested_by_a"],
                "compatibility_score": score,
                "score_breakdown": breakdown,
                "match_explanation": explanations,
                "status": "suggested",
                "acceptance_status": {user["id"]: "pending", partner["user_id"]: "pending"},
                "created_at": now,
                "expires_at": expires_at,
            }
            ins = await db.match_recommendations.insert_one(new_doc)
            new_doc["_id"] = ins.inserted_id
            results.append(serialize_direct_match(new_doc))

    results.sort(key=lambda m: m["compatibility_score"], reverse=True)

    alternatives = None
    if not results:
        all_skills = await _find_all(db.skills, {}, limit=200)
        pub_courses = await _find_all(db.courses, {"status": "published"}, limit=50)
        alternatives = build_alternative_suggestions(
            my_profile, my_prefs, all_skills, others, pub_courses
        )

    return {"matches": results, "alternatives": alternatives}


async def get_direct_recommendations(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    docs = await _find_all(db.match_recommendations, {}, limit=200)
    mine = [d for d in docs if u_oid in d.get("participant_ids", [])]
    return [serialize_direct_match(d) for d in mine]


async def request_direct_match(match_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    m_oid = _oid(match_id, "match ID")
    doc = await db.match_recommendations.find_one({"_id": m_oid})
    if not doc:
        raise AppException(
            message="Match recommendation not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="MATCH_NOT_FOUND",
        )

    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException(
            message="You are not a participant in this match.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    if doc.get("status") in {"requested", "active"}:
        raise AppException(
            message="A request has already been sent for this match.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="DUPLICATE_REQUEST",
        )

    acceptance = dict(doc.get("acceptance_status", {}))
    acceptance[user["id"]] = "accepted"
    await db.match_recommendations.update_one(
        {"_id": m_oid},
        {"$set": {"status": "requested", "acceptance_status": acceptance}},
    )
    updated = await db.match_recommendations.find_one({"_id": m_oid})
    return serialize_direct_match(updated)


async def respond_direct_match(
    match_id: str,
    decision: str,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    m_oid = _oid(match_id, "match ID")
    doc = await db.match_recommendations.find_one({"_id": m_oid})
    if not doc:
        raise AppException(
            message="Match not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="MATCH_NOT_FOUND",
        )

    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException(
            message="You are not authorized to respond to this match.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    now = datetime.now(timezone.utc)
    expires_at = doc.get("expires_at")
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
    if expires_at is not None and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at and expires_at <= now:
        await db.match_recommendations.update_one({"_id": m_oid}, {"$set": {"status": "expired"}})
        raise AppException(
            message="This match proposal has expired.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="MATCH_EXPIRED",
        )

    acceptance = dict(doc.get("acceptance_status", {}))
    if decision == "reject":
        acceptance[user["id"]] = "rejected"
        next_status = "rejected"
    else:
        acceptance[user["id"]] = "accepted"
        all_accepted = all(
            acceptance.get(str(pid)) == "accepted" for pid in doc.get("participant_ids", [])
        )
        next_status = "active" if all_accepted else "requested"

    await db.match_recommendations.update_one(
        {"_id": m_oid},
        {"$set": {"status": next_status, "acceptance_status": acceptance}},
    )
    updated = await db.match_recommendations.find_one({"_id": m_oid})
    return serialize_direct_match(updated)


async def discover_circular_exchanges(
    user: Dict[str, Any],
    min_size: int = 3,
    max_size: int = 4,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    my_profile = await get_or_create_profile(user)
    my_prefs = await get_or_create_preferences(user)

    if not my_prefs.get("matching_enabled", True):
        return {"exchanges": [], "alternatives": None}

    candidates = await _load_candidate_pool(limit=80)
    cand_map = {c["user_id"]: c for c in candidates}
    cycles = detect_circular_exchanges(
        start_user_id=user["id"],
        candidates=candidates,
        min_size=min_size,
        max_size=max_size,
        max_cycles=8,
    )

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=7)
    results: List[Dict[str, Any]] = []

    for edges in cycles:
        p_ids_str = [e["from_user_id"] for e in edges]
        p_oids = [parse_uuid(uid) for uid in p_ids_str]

        avg_p = round(sum(e["proficiency_score"] for e in edges) / len(edges), 1)
        avg_t = round(sum(e["availability_score"] for e in edges) / len(edges), 1)
        avg_l = round(sum(e["language_score"] for e in edges) / len(edges), 1)
        r_score = reliability_score_from_feedback([])
        total_score = round(0.40 * 100.0 + 0.20 * avg_p + 0.15 * avg_t + 0.10 * avg_l + 0.10 * 65.0 + 0.05 * r_score, 1)

        breakdown = {
            "skill_score": 100.0,
            "proficiency_score": avg_p,
            "availability_score": avg_t,
            "language_score": avg_l,
            "format_score": 65.0,
            "reliability_score": r_score,
        }
        explanations = build_cycle_explanations(edges, total_score)
        participants_summary = [_to_participant_summary(cand_map[uid]) for uid in p_ids_str if uid in cand_map]
        skill_assignments = [
            {
                "teacher": e["from_user_name"],
                "learner": e["to_user_name"],
                "skill_name": e["skill_name"],
            }
            for e in edges
        ]

        sorted_oids = sorted(p_oids)
        existing = None
        for doc in await _find_all(db.exchange_groups, {}, limit=200):
            if sorted(doc.get("participant_ids", [])) == sorted_oids and doc.get("status") in {
                "suggested",
                "requested",
                "active",
            }:
                existing = doc
                break

        if existing:
            results.append(serialize_circular_exchange(existing))
        else:
            new_doc = {
                "participant_ids": p_oids,
                "participants": participants_summary,
                "cycle_edges": edges,
                "skill_assignments": skill_assignments,
                "compatibility_score": total_score,
                "score_breakdown": breakdown,
                "match_explanation": explanations,
                "status": "suggested",
                "acceptance_status": {uid: "pending" for uid in p_ids_str},
                "created_at": now,
                "expires_at": expires_at,
            }
            ins = await db.exchange_groups.insert_one(new_doc)
            new_doc["_id"] = ins.inserted_id
            results.append(serialize_circular_exchange(new_doc))

    alternatives = None
    if not results:
        all_skills = await _find_all(db.skills, {}, limit=200)
        pub_courses = await _find_all(db.courses, {"status": "published"}, limit=50)
        others = [c for c in candidates if c["user_id"] != user["id"]]
        alternatives = build_alternative_suggestions(
            my_profile, my_prefs, all_skills, others, pub_courses
        )

    return {"exchanges": results, "alternatives": alternatives}


async def get_circular_recommendations(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    docs = await _find_all(db.exchange_groups, {}, limit=200)
    mine = [d for d in docs if u_oid in d.get("participant_ids", [])]
    return [serialize_circular_exchange(d) for d in mine]


async def respond_circular_exchange(
    exchange_id: str,
    decision: str,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    e_oid = _oid(exchange_id, "exchange ID")
    doc = await db.exchange_groups.find_one({"_id": e_oid})
    if not doc:
        raise AppException(
            message="Circular exchange not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="EXCHANGE_NOT_FOUND",
        )

    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException(
            message="You are not a participant in this circular exchange.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    now = datetime.now(timezone.utc)
    expires_at = doc.get("expires_at")
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
    if expires_at is not None and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at and expires_at <= now:
        await db.exchange_groups.update_one({"_id": e_oid}, {"$set": {"status": "expired"}})
        raise AppException(
            message="This circular exchange proposal has expired.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="EXCHANGE_EXPIRED",
        )

    acceptance = dict(doc.get("acceptance_status", {}))
    if decision == "reject":
        acceptance[user["id"]] = "rejected"
        next_status = "rejected"
    else:
        acceptance[user["id"]] = "accepted"
        all_accepted = all(
            acceptance.get(str(pid)) == "accepted" for pid in doc.get("participant_ids", [])
        )
        next_status = "active" if all_accepted else "requested"

    await db.exchange_groups.update_one(
        {"_id": e_oid},
        {"$set": {"status": next_status, "acceptance_status": acceptance}},
    )
    updated = await db.exchange_groups.find_one({"_id": e_oid})
    return serialize_circular_exchange(updated)


async def get_my_exchanges(user: Dict[str, Any]) -> Dict[str, Any]:
    direct = await get_direct_recommendations(user)
    circular = await get_circular_recommendations(user)
    return {"direct": direct, "circular": circular}


async def _find_exchange_doc(item_id: UUID):
    db = DatabaseService.get_db()
    doc = await db.match_recommendations.find_one({"_id": item_id})
    if doc:
        return "direct", doc, db.match_recommendations
    doc = await db.exchange_groups.find_one({"_id": item_id})
    if doc:
        return "circular", doc, db.exchange_groups
    return None, None, None


async def get_exchange_detail(item_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    oid = _oid(item_id, "exchange ID")
    kind, doc, _ = await _find_exchange_doc(oid)
    if not doc:
        raise AppException(
            message="Exchange not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="EXCHANGE_NOT_FOUND",
        )
    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException(
            message="You do not have access to this exchange.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )
    if kind == "direct":
        return {"kind": "direct", "item": serialize_direct_match(doc)}
    return {"kind": "circular", "item": serialize_circular_exchange(doc)}


async def cancel_or_report_exchange(
    item_id: str,
    payload: CancelOrReportRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    oid = _oid(item_id, "exchange ID")
    kind, doc, col = await _find_exchange_doc(oid)
    if not doc:
        raise AppException(
            message="Exchange not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="EXCHANGE_NOT_FOUND",
        )
    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException(
            message="You are not authorized to modify this exchange.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    next_status = "reported" if payload.action == "report" else "cancelled"
    await col.update_one(
        {"_id": oid},
        {"$set": {"status": next_status, "status_reason": payload.reason.strip()}},
    )
    updated = await col.find_one({"_id": oid})
    return (
        serialize_direct_match(updated)
        if kind == "direct"
        else serialize_circular_exchange(updated)
    )


async def create_exchange_session(
    exchange_id: str,
    payload: SessionCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    oid = _oid(exchange_id, "exchange ID")
    _, doc, _ = await _find_exchange_doc(oid)
    if not doc:
        raise AppException(
            message="Exchange not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="EXCHANGE_NOT_FOUND",
        )
    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException(
            message="Only exchange participants can schedule sessions.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )
    if doc.get("status") != "active":
        raise AppException(
            message="Sessions can only be scheduled for active exchanges.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="EXCHANGE_NOT_ACTIVE",
        )

    now = datetime.now(timezone.utc)
    sess = {
        "exchange_id": oid,
        "created_by": parse_uuid(user["id"]),
        "title": payload.title.strip(),
        "date_label": payload.date_label.strip(),
        "time_label": payload.time_label.strip(),
        "notes": payload.notes.strip(),
        "status": "scheduled",
        "created_at": now,
    }
    res = await db.exchange_sessions.insert_one(sess)
    return {
        "session_id": str(res.inserted_id),
        "exchange_id": str(oid),
        "created_by": user["id"],
        "title": sess["title"],
        "date_label": sess["date_label"],
        "time_label": sess["time_label"],
        "notes": sess["notes"],
        "status": sess["status"],
        "created_at": now,
    }


async def list_exchange_sessions(exchange_id: str, user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    oid = _oid(exchange_id, "exchange ID")
    _, doc, _ = await _find_exchange_doc(oid)
    if not doc:
        raise AppException(
            message="Exchange not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="EXCHANGE_NOT_FOUND",
        )
    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException(
            message="You do not have access to this exchange's sessions.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    docs = await _find_all(db.exchange_sessions, {"exchange_id": oid}, limit=100)
    return [
        {
            "session_id": str(d["_id"]),
            "exchange_id": str(d["exchange_id"]),
            "created_by": str(d["created_by"]),
            "title": d["title"],
            "date_label": d["date_label"],
            "time_label": d["time_label"],
            "notes": d.get("notes", ""),
            "status": d.get("status", "scheduled"),
            "created_at": d["created_at"],
        }
        for d in docs
    ]


async def submit_exchange_feedback(
    exchange_id: str,
    payload: FeedbackCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    oid = _oid(exchange_id, "exchange ID")
    _, doc, _ = await _find_exchange_doc(oid)
    if not doc:
        raise AppException(
            message="Exchange not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="EXCHANGE_NOT_FOUND",
        )
    if parse_uuid(user["id"]) not in doc.get("participant_ids", []):
        raise AppException(
            message="Only exchange participants can submit feedback.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    u_oid = parse_uuid(user["id"])
    now = datetime.now(timezone.utc)
    await db.exchange_feedback.update_one(
        {"exchange_id": oid, "user_id": u_oid},
        {
            "$set": {
                "exchange_id": oid,
                "user_id": u_oid,
                "rating": payload.rating,
                "comment": payload.comment.strip(),
                "created_at": now,
            }
        },
        upsert=True,
    )
    return {
        "exchange_id": str(oid),
        "rating": payload.rating,
        "comment": payload.comment.strip(),
        "created_at": now,
    }
