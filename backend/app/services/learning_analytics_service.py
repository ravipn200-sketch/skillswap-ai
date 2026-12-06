from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid

from app.services.database_service import DatabaseService


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 1000) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


def _to_utc_date(val: Any) -> Optional[date]:
    if isinstance(val, datetime):
        if val.tzinfo is None:
            return val.date()
        return val.astimezone(timezone.utc).date()
    if isinstance(val, str):
        try:
            dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
            return dt.astimezone(timezone.utc).date()
        except ValueError:
            return None
    return None


def _compute_streaks(active_dates: List[date]) -> Dict[str, int]:
    if not active_dates:
        return {"current_streak_days": 0, "longest_streak_days": 0, "active_days_count": 0}

    unique_sorted = sorted(set(active_dates))
    longest = 1
    run = 1
    for idx in range(1, len(unique_sorted)):
        if (unique_sorted[idx] - unique_sorted[idx - 1]).days == 1:
            run += 1
            longest = max(longest, run)
        else:
            run = 1

    today = datetime.now(timezone.utc).date()
    current = 0
    if unique_sorted[-1] in (today, today - timedelta(days=1)):
        current = 1
        for idx in range(len(unique_sorted) - 1, 0, -1):
            if (unique_sorted[idx] - unique_sorted[idx - 1]).days == 1:
                current += 1
            else:
                break

    return {
        "current_streak_days": current,
        "longest_streak_days": longest,
        "active_days_count": len(unique_sorted),
    }


async def get_course_progress_list(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])
    enrollments = await _find_all(db.enrollments, {"user_id": user_oid}, limit=500)
    results: List[Dict[str, Any]] = []

    for enr in enrollments:
        course = await db.courses.find_one({"_id": enr["course_id"]}) if enr.get("course_id") else None
        completed_lessons = list(enr.get("completed_lessons", []))
        total_lessons = int(enr.get("total_lessons", 0))
        if course and total_lessons == 0:
            total_lessons = sum(len(s.get("lessons", [])) for s in course.get("sections", []))
        pct = round((len(completed_lessons) / total_lessons) * 100) if total_lessons > 0 else int(enr.get("progress_percentage", 0))

        instructor_name = enr.get("instructor") or "SkillSwap Instructor"
        if course and course.get("instructor_id"):
            inst_doc = await db.users.find_one({"_id": course["instructor_id"]})
            if inst_doc:
                instructor_name = inst_doc.get("full_name") or instructor_name

        enrolled_at = enr.get("enrolled_at")
        last_accessed = enr.get("last_accessed_at") or enr.get("last_accessed")
        completed_at = enr.get("completed_at")

        results.append(
            {
                "enrollment_id": str(enr.get("_id", "")),
                "course_id": str(enr.get("course_id", "")),
                "title": (course or {}).get("title") or enr.get("title") or "Untitled Course",
                "instructor": instructor_name,
                "completion_percentage": pct,
                "completed_lessons": len(completed_lessons),
                "total_lessons": total_lessons,
                "enrolled_at": enrolled_at.isoformat() if hasattr(enrolled_at, "isoformat") else enrolled_at,
                "last_accessed_at": last_accessed.isoformat() if hasattr(last_accessed, "isoformat") else last_accessed,
                "completed_at": completed_at.isoformat() if hasattr(completed_at, "isoformat") else completed_at,
                "status": "completed" if (enr.get("status") == "completed" or pct == 100) else "active",
            }
        )
    return results


async def get_progress_overview(user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])

    enrollments = await _find_all(db.enrollments, {"user_id": user_oid}, limit=500)
    activities = await _find_all(db.learning_activity, {"user_id": user_oid}, limit=2000)
    roadmaps = await _find_all(db.learning_roadmaps, {"user_id": user_oid}, limit=200)
    user_achievements = await _find_all(db.user_achievements, {"user_id": user_oid}, limit=200)
    certificates = await _find_all(db.certificates, {"user_id": user_oid, "status": "issued"}, limit=200)

    # Completed skill exchange & mentorship sessions
    all_exchange_sessions = await _find_all(db.exchange_sessions, {"status": "completed"}, limit=500)
    completed_exchange_sessions = sum(
        1 for s in all_exchange_sessions
        if user["id"] in [str(pid) for pid in (s.get("participant_ids") or [])]
    )

    all_learning_sessions = await _find_all(db.learning_sessions, {"status": "completed"}, limit=500)
    completed_mentorship_sessions = sum(
        1 for s in all_learning_sessions
        if user["id"] in [str(pid) for pid in (s.get("participant_ids") or [])]
    )

    courses_enrolled = len(enrollments)
    courses_completed = sum(
        1 for e in enrollments
        if e.get("status") == "completed" or int(e.get("progress_percentage", 0)) == 100
    )
    lessons_completed = sum(len(e.get("completed_lessons", [])) for e in enrollments)

    total_minutes = sum(int(a.get("duration_minutes", 0)) for a in activities)
    legacy_hours = sum(float(a.get("hours", 0.0)) for a in activities)
    learning_hours = round((total_minutes / 60.0) + legacy_hours, 1)

    roadmap_milestones_completed = 0
    for rm in roadmaps:
        for milestone in rm.get("milestones", []):
            if milestone.get("completed") or milestone.get("status") == "completed":
                roadmap_milestones_completed += 1
        for stage in rm.get("stages", []):
            for milestone in stage.get("milestones", []):
                if milestone.get("completed") or milestone.get("status") == "completed":
                    roadmap_milestones_completed += 1

    return {
        "courses_enrolled": courses_enrolled,
        "courses_completed": courses_completed,
        "lessons_completed": lessons_completed,
        "learning_hours": learning_hours,
        "learning_minutes": total_minutes,
        "roadmap_milestones_completed": roadmap_milestones_completed,
        "skill_exchange_sessions_completed": completed_exchange_sessions,
        "mentorship_sessions_completed": completed_mentorship_sessions,
        "achievements_earned": len(user_achievements),
        "certificates_issued": len(certificates),
    }


async def get_learning_analytics(user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])

    activities = await _find_all(db.learning_activity, {"user_id": user_oid}, limit=2000)
    enrollments = await _find_all(db.enrollments, {"user_id": user_oid}, limit=500)
    quiz_attempts = await _find_all(db.quiz_attempts, {"user_id": user_oid}, limit=500)
    ai_quiz_attempts = await _find_all(db.ai_quiz_attempts, {"user_id": user_oid}, limit=500)
    assignment_subs = await _find_all(db.assignment_submissions, {"user_id": user_oid}, limit=500)
    roadmaps = await _find_all(db.learning_roadmaps, {"user_id": user_oid}, limit=200)

    daily_map: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"activities": 0, "duration_minutes": 0})
    weekly_map: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"activities": 0, "duration_minutes": 0})
    monthly_map: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"activities": 0, "duration_minutes": 0})
    skill_map: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"activities": 0, "duration_minutes": 0})
    active_dates: List[date] = []

    total_minutes = 0
    for act in activities:
        mins = int(act.get("duration_minutes", 0))
        total_minutes += mins
        dt = _to_utc_date(act.get("occurred_at") or act.get("created_at"))
        if dt:
            active_dates.append(dt)
            d_key = dt.isoformat()
            iso_year, iso_week, _ = dt.isocalendar()
            w_key = f"{iso_year}-W{iso_week:02d}"
            m_key = dt.strftime("%Y-%m")

            daily_map[d_key]["activities"] += 1
            daily_map[d_key]["duration_minutes"] += mins
            weekly_map[w_key]["activities"] += 1
            weekly_map[w_key]["duration_minutes"] += mins
            monthly_map[m_key]["activities"] += 1
            monthly_map[m_key]["duration_minutes"] += mins

        skill_key = str(act.get("skill_id") or "general")
        skill_map[skill_key]["activities"] += 1
        skill_map[skill_key]["duration_minutes"] += mins

    daily_series = [
        {"period": k, "activities": v["activities"], "duration_minutes": v["duration_minutes"], "hours": round(v["duration_minutes"] / 60.0, 2)}
        for k, v in sorted(daily_map.items())
    ]
    weekly_series = [
        {"period": k, "activities": v["activities"], "duration_minutes": v["duration_minutes"], "hours": round(v["duration_minutes"] / 60.0, 2)}
        for k, v in sorted(weekly_map.items())
    ]
    monthly_series = [
        {"period": k, "activities": v["activities"], "duration_minutes": v["duration_minutes"], "hours": round(v["duration_minutes"] / 60.0, 2)}
        for k, v in sorted(monthly_map.items())
    ]

    # Skill name lookup
    skill_breakdown: List[Dict[str, Any]] = []
    for sk, stats in skill_map.items():
        skill_name = "General Learning"
        if sk != "general" and is_valid_uuid(sk):
            s_doc = await db.skills.find_one({"_id": parse_uuid(sk)})
            if s_doc:
                skill_name = s_doc.get("name", sk)
        skill_breakdown.append(
            {
                "skill_id": None if sk == "general" else sk,
                "skill_name": skill_name,
                "activities": stats["activities"],
                "duration_minutes": stats["duration_minutes"],
                "hours": round(stats["duration_minutes"] / 60.0, 2),
            }
        )

    courses_enrolled = len(enrollments)
    courses_completed = sum(
        1 for e in enrollments
        if e.get("status") == "completed" or int(e.get("progress_percentage", 0)) == 100
    )
    course_completion_rate = round((courses_completed / courses_enrolled) * 100, 1) if courses_enrolled > 0 else 0.0

    all_quiz_scores = [
        float(a.get("score_percent", a.get("score_percentage", a.get("score", 0))))
        for a in quiz_attempts + ai_quiz_attempts
    ]
    quiz_perf = {
        "attempts_count": len(all_quiz_scores),
        "average_score": round(sum(all_quiz_scores) / len(all_quiz_scores), 1) if all_quiz_scores else 0.0,
        "best_score": round(max(all_quiz_scores), 1) if all_quiz_scores else 0.0,
        "passed_count": sum(1 for a in quiz_attempts if a.get("passed"))
        + sum(1 for a in ai_quiz_attempts if float(a.get("score_percent", a.get("score_percentage", 0))) >= 70),
    }

    reviewed_subs = [s for s in assignment_subs if s.get("score") is not None]
    assignment_perf = {
        "submitted_count": len(assignment_subs),
        "reviewed_count": len(reviewed_subs),
        "average_score": round(sum(float(s["score"]) for s in reviewed_subs) / len(reviewed_subs), 1) if reviewed_subs else 0.0,
    }

    total_milestones = 0
    completed_milestones = 0
    completed_roadmaps = 0
    for rm in roadmaps:
        rm_total = 0
        rm_done = 0
        for ms in rm.get("milestones", []):
            rm_total += 1
            if ms.get("completed") or ms.get("status") == "completed":
                rm_done += 1
        for stage in rm.get("stages", []):
            for ms in stage.get("milestones", []):
                rm_total += 1
                if ms.get("completed") or ms.get("status") == "completed":
                    rm_done += 1
        total_milestones += rm_total
        completed_milestones += rm_done
        if (rm_total > 0 and rm_done == rm_total) or rm.get("status") == "completed":
            completed_roadmaps += 1

    roadmap_progress = {
        "total_roadmaps": len(roadmaps),
        "completed_roadmaps": completed_roadmaps,
        "total_milestones": total_milestones,
        "completed_milestones": completed_milestones,
        "completion_rate": round((completed_milestones / total_milestones) * 100, 1) if total_milestones > 0 else 0.0,
    }

    return {
        "total_learning_minutes": total_minutes,
        "total_learning_hours": round(total_minutes / 60.0, 1),
        "daily_activity": daily_series,
        "weekly_activity": weekly_series,
        "monthly_activity": monthly_series,
        "course_completion_rate": course_completion_rate,
        "quiz_performance": quiz_perf,
        "assignment_completion": assignment_perf,
        "roadmap_progress": roadmap_progress,
        "skill_wise_activity": skill_breakdown,
        "learning_consistency": _compute_streaks(active_dates),
    }
