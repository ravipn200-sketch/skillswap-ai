from datetime import datetime, timezone
from typing import Any, Dict, List
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.exceptions import AppException
from app.schemas.progress_schemas import SkillProficiencyUpdateRequest
from app.services.database_service import DatabaseService
from app.services.profile_service import get_or_create_profile


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 500) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


async def get_user_skill_progress(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Aggregate skill development across profile goals, activity, courses, and assessments."""
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])
    profile = await get_or_create_profile(user)

    progress_docs = await _find_all(db.skill_progress, {"user_id": user_oid}, limit=200)
    progress_by_skill = {str(d["skill_id"]): d for d in progress_docs}

    activities = await _find_all(db.learning_activity, {"user_id": user_oid}, limit=1000)
    enrollments = await _find_all(db.enrollments, {"user_id": user_oid}, limit=200)
    quiz_attempts = await _find_all(db.quiz_attempts, {"user_id": user_oid}, limit=500)
    roadmaps = await _find_all(db.learning_roadmaps, {"user_id": user_oid}, limit=100)

    # Map course_id -> skill_id
    course_skill_map: Dict[str, str] = {}
    for enr in enrollments:
        if enr.get("course_id"):
            course = await db.courses.find_one({"_id": enr["course_id"]})
            if course and course.get("skill_id"):
                course_skill_map[str(enr["course_id"])] = str(course["skill_id"])

    # Gather distinct skill_ids from profile learning_goals, saved_skills, and skill_progress
    skill_meta: Dict[str, Dict[str, Any]] = {}
    for goal in profile.get("learning_goals", []):
        sid = str(goal.get("skill_id") or goal.get("id") or "")
        if sid:
            skill_meta[sid] = {
                "skill_name": goal.get("skill_name") or goal.get("name") or sid,
                "initial_proficiency": goal.get("current_level") or "beginner",
                "target_proficiency": goal.get("target_level") or "intermediate",
                "related_goal": goal.get("goal") or goal.get("skill_name") or "Skill mastery",
            }

    for sid, pdoc in progress_by_skill.items():
        if sid not in skill_meta:
            skill_doc = await db.skills.find_one({"_id": parse_uuid(sid)}) if is_valid_uuid(sid) else None
            skill_meta[sid] = {
                "skill_name": (skill_doc or {}).get("name") or sid,
                "initial_proficiency": pdoc.get("initial_proficiency") or "beginner",
                "target_proficiency": pdoc.get("target_proficiency") or "intermediate",
                "related_goal": None,
            }

    results: List[Dict[str, Any]] = []
    for sid, meta in skill_meta.items():
        pdoc = progress_by_skill.get(sid, {})
        skill_acts = [a for a in activities if str(a.get("skill_id") or "") == sid]
        learning_minutes = sum(int(a.get("duration_minutes", 0)) for a in skill_acts)

        # Evidence from completed courses & passed quizzes linked to this skill
        evidence: List[Dict[str, Any]] = []
        completed_courses_for_skill = 0
        for enr in enrollments:
            if course_skill_map.get(str(enr.get("course_id"))) == sid:
                if enr.get("status") == "completed" or int(enr.get("progress_percentage", 0)) == 100:
                    completed_courses_for_skill += 1
                    evidence.append({"type": "course_completion", "entity_id": str(enr["course_id"])})

        passed_quizzes_for_skill = []
        for qa in quiz_attempts:
            if course_skill_map.get(str(qa.get("course_id"))) == sid and qa.get("passed"):
                passed_quizzes_for_skill.append(qa)
                evidence.append(
                    {
                        "type": "quiz_passed",
                        "entity_id": str(qa.get("quiz_id", "")),
                        "score_percent": qa.get("score_percent", 0),
                    }
                )

        # Explicit, transparent rule for assessment-supported proficiency
        assessment_proficiency = None
        if completed_courses_for_skill >= 2 and passed_quizzes_for_skill:
            avg_q = sum(float(q.get("score_percent", 0)) for q in passed_quizzes_for_skill) / len(passed_quizzes_for_skill)
            if avg_q >= 85:
                assessment_proficiency = "advanced"
            else:
                assessment_proficiency = "intermediate"
        elif completed_courses_for_skill >= 1 or len(passed_quizzes_for_skill) >= 1:
            assessment_proficiency = "intermediate"

        completed_milestones = 0
        for rm in roadmaps:
            if str(rm.get("skill_id") or "") == sid or (rm.get("topic") or "").lower() == meta["skill_name"].lower():
                for ms in rm.get("milestones", []):
                    if ms.get("completed") or ms.get("status") == "completed":
                        completed_milestones += 1

        next_steps: List[str] = []
        if completed_courses_for_skill == 0:
            next_steps.append(f"Complete a structured course in {meta['skill_name']}.")
        if not passed_quizzes_for_skill:
            next_steps.append("Pass a course quiz or AI assessment to earn assessment-supported evidence.")
        if completed_milestones == 0:
            next_steps.append("Track milestones in a personalized learning roadmap.")

        results.append(
            {
                "skill_id": sid,
                "skill_name": meta["skill_name"],
                "initial_self_reported_proficiency": pdoc.get("initial_proficiency") or meta["initial_proficiency"],
                "current_self_reported_proficiency": pdoc.get("current_self_reported_proficiency") or meta["initial_proficiency"],
                "assessment_supported_proficiency": assessment_proficiency,
                "target_proficiency": pdoc.get("target_proficiency") or meta["target_proficiency"],
                "learning_minutes": learning_minutes,
                "learning_hours": round(learning_minutes / 60.0, 1),
                "related_goal": meta["related_goal"],
                "completed_milestones": completed_milestones,
                "evidence": evidence,
                "suggested_next_steps": next_steps,
                "notes": pdoc.get("notes"),
            }
        )

    return results


async def update_self_reported_proficiency(
    user: Dict[str, Any],
    payload: SkillProficiencyUpdateRequest,
) -> Dict[str, Any]:
    """Update user's self-reported proficiency without altering assessment-supported proficiency."""
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])

    skill_doc = None
    if is_valid_uuid(payload.skill_id):
        skill_doc = await db.skills.find_one({"_id": parse_uuid(payload.skill_id)})
    if not skill_doc:
        profile = await get_or_create_profile(user)
        in_profile = any(
            str(g.get("skill_id") or g.get("id") or "") == payload.skill_id
            for g in profile.get("learning_goals", [])
        )
        if not in_profile:
            raise AppException(
                message="Skill not found in catalog or user profile.",
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="SKILL_NOT_FOUND",
            )

    now = datetime.now(timezone.utc)
    existing = await db.skill_progress.find_one({"user_id": user_oid, "skill_id": payload.skill_id})
    initial_level = (existing or {}).get("initial_proficiency") or payload.current_proficiency

    updates: Dict[str, Any] = {
        "current_self_reported_proficiency": payload.current_proficiency,
        "updated_at": now,
    }
    if payload.target_proficiency is not None:
        updates["target_proficiency"] = payload.target_proficiency
    if payload.notes is not None:
        updates["notes"] = payload.notes

    await db.skill_progress.update_one(
        {"user_id": user_oid, "skill_id": payload.skill_id},
        {
            "$set": updates,
            "$setOnInsert": {
                "user_id": user_oid,
                "skill_id": payload.skill_id,
                "initial_proficiency": initial_level,
                "created_at": now,
            },
        },
        upsert=True,
    )

    items = await get_user_skill_progress(user)
    for item in items:
        if item["skill_id"] == payload.skill_id:
            return item
    return {
        "skill_id": payload.skill_id,
        "current_self_reported_proficiency": payload.current_proficiency,
        "target_proficiency": payload.target_proficiency,
    }
