from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid

from app.services.database_service import DatabaseService
from app.services.learning_analytics_service import get_learning_analytics
from app.services.notification_service import create_notification


DEFAULT_ACHIEVEMENTS: List[Dict[str, Any]] = [
    {
        "achievement_key": "first_course_enrolled",
        "title": "First Course Enrolled",
        "description": "Enrolled in your very first SkillSwap AI course.",
        "category": "Learning",
        "badge_icon": "BookOpen",
        "rule_metric": "courses_enrolled",
        "threshold": 1,
    },
    {
        "achievement_key": "first_course_completed",
        "title": "First Course Completed",
        "description": "Completed 100% of lessons in a course.",
        "category": "Learning",
        "badge_icon": "GraduationCap",
        "rule_metric": "courses_completed",
        "threshold": 1,
    },
    {
        "achievement_key": "five_courses_completed",
        "title": "Five Courses Completed",
        "description": "Completed five full courses across the marketplace.",
        "category": "Learning",
        "badge_icon": "Award",
        "rule_metric": "courses_completed",
        "threshold": 5,
    },
    {
        "achievement_key": "ten_lessons_completed",
        "title": "Ten Lessons Completed",
        "description": "Finished at least 10 individual course lessons.",
        "category": "Learning",
        "badge_icon": "CheckCircle2",
        "rule_metric": "lessons_completed",
        "threshold": 10,
    },
    {
        "achievement_key": "learning_roadmap_completed",
        "title": "Learning Roadmap Completed",
        "description": "Completed all milestones in a personalized learning roadmap.",
        "category": "Learning",
        "badge_icon": "Map",
        "rule_metric": "completed_roadmaps",
        "threshold": 1,
    },
    {
        "achievement_key": "first_quiz_completed",
        "title": "First Quiz Completed",
        "description": "Submitted your first course or AI practice quiz.",
        "category": "Assessment",
        "badge_icon": "ClipboardCheck",
        "rule_metric": "quizzes_completed",
        "threshold": 1,
    },
    {
        "achievement_key": "perfect_quiz_score",
        "title": "Perfect Quiz Score",
        "description": "Achieved a 100% score on a quiz assessment.",
        "category": "Assessment",
        "badge_icon": "Sparkles",
        "rule_metric": "perfect_quizzes",
        "threshold": 1,
    },
    {
        "achievement_key": "ten_quizzes_completed",
        "title": "Ten Quizzes Completed",
        "description": "Completed 10 quiz assessments.",
        "category": "Assessment",
        "badge_icon": "Target",
        "rule_metric": "quizzes_completed",
        "threshold": 10,
    },
    {
        "achievement_key": "assignment_excellence",
        "title": "Assignment Excellence",
        "description": "Earned 90% or higher on a reviewed assignment.",
        "category": "Assessment",
        "badge_icon": "Star",
        "rule_metric": "excellent_assignments",
        "threshold": 1,
    },
    {
        "achievement_key": "first_community_joined",
        "title": "First Community Joined",
        "description": "Joined a SkillSwap AI learning community.",
        "category": "Community",
        "badge_icon": "Users",
        "rule_metric": "communities_joined",
        "threshold": 1,
    },
    {
        "achievement_key": "first_discussion_posted",
        "title": "First Discussion Posted",
        "description": "Started a discussion thread in a community.",
        "category": "Community",
        "badge_icon": "MessageSquare",
        "rule_metric": "community_posts_created",
        "threshold": 1,
    },
    {
        "achievement_key": "helpful_contributor",
        "title": "Helpful Contributor",
        "description": "Shared 5 or more helpful comments in community discussions.",
        "category": "Community",
        "badge_icon": "HeartHandshake",
        "rule_metric": "community_comments_created",
        "threshold": 5,
    },
    {
        "achievement_key": "mentorship_participant",
        "title": "Mentorship Participant",
        "description": "Connected in an active mentorship relationship.",
        "category": "Community",
        "badge_icon": "Compass",
        "rule_metric": "mentorship_relationships",
        "threshold": 1,
    },
    {
        "achievement_key": "first_direct_exchange_completed",
        "title": "First Direct Exchange Completed",
        "description": "Completed a verified direct reciprocal skill exchange session.",
        "category": "Skill Exchange",
        "badge_icon": "RefreshCw",
        "rule_metric": "direct_exchanges_completed",
        "threshold": 1,
    },
    {
        "achievement_key": "first_circular_exchange_completed",
        "title": "First Circular Exchange Completed",
        "description": "Completed a multi-person circular skill exchange cycle.",
        "category": "Skill Exchange",
        "badge_icon": "Orbit",
        "rule_metric": "circular_exchanges_completed",
        "threshold": 1,
    },
    {
        "achievement_key": "knowledge_sharer",
        "title": "Knowledge Sharer",
        "description": "Added teaching skills to share knowledge with peers.",
        "category": "Skill Exchange",
        "badge_icon": "Lightbulb",
        "rule_metric": "teaching_skills_count",
        "threshold": 1,
    },
    {
        "achievement_key": "three_day_streak",
        "title": "Three-Day Learning Streak",
        "description": "Recorded verified learning activity across 3 consecutive days.",
        "category": "Consistency",
        "badge_icon": "Flame",
        "rule_metric": "longest_streak_days",
        "threshold": 3,
    },
    {
        "achievement_key": "seven_day_streak",
        "title": "Seven-Day Learning Streak",
        "description": "Recorded verified learning activity across 7 consecutive days.",
        "category": "Consistency",
        "badge_icon": "Flame",
        "rule_metric": "longest_streak_days",
        "threshold": 7,
    },
    {
        "achievement_key": "thirty_day_streak",
        "title": "Thirty-Day Learning Streak",
        "description": "Recorded verified learning activity across 30 consecutive days.",
        "category": "Consistency",
        "badge_icon": "Trophy",
        "rule_metric": "longest_streak_days",
        "threshold": 30,
    },
]


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 1000) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


async def ensure_achievement_definitions() -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    for item in DEFAULT_ACHIEVEMENTS:
        existing = await db.achievements.find_one({"achievement_key": item["achievement_key"]})
        if not existing:
            await db.achievements.insert_one({**item, "is_active": True})
    return await _find_all(db.achievements, {"is_active": True}, limit=200)


async def _compute_user_metrics(user: Dict[str, Any]) -> Dict[str, int]:
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])

    enrollments = await _find_all(db.enrollments, {"user_id": user_oid}, limit=500)
    quiz_attempts = await _find_all(db.quiz_attempts, {"user_id": user_oid}, limit=500)
    ai_quiz_attempts = await _find_all(db.ai_quiz_attempts, {"user_id": user_oid}, limit=500)
    assignments = await _find_all(db.assignment_submissions, {"user_id": user_oid}, limit=500)
    roadmaps = await _find_all(db.learning_roadmaps, {"user_id": user_oid}, limit=200)
    memberships = await _find_all(db.community_members, {"user_id": user_oid}, limit=200)
    posts = await _find_all(db.community_posts, {"author_id": user_oid}, limit=200)
    comments = await _find_all(db.community_comments, {"author_id": user_oid}, limit=200)
    profile = await db.profiles.find_one({"user_id": user_oid}) or {}

    all_mentorships = await _find_all(db.mentorship_relationships, {"status": "active"}, limit=500)
    mentorship_count = sum(
        1 for m in all_mentorships
        if str(m.get("mentor_id")) == user["id"] or str(m.get("learner_id")) == user["id"]
    )

    all_exchanges = await _find_all(db.exchange_sessions, {"status": "completed"}, limit=500)
    direct_completed = sum(
        1 for s in all_exchanges
        if s.get("exchange_type", "direct") == "direct"
        and user["id"] in [str(p) for p in (s.get("participant_ids") or [])]
    )
    circular_completed = sum(
        1 for s in all_exchanges
        if s.get("exchange_type") == "circular"
        and user["id"] in [str(p) for p in (s.get("participant_ids") or [])]
    )

    analytics = await get_learning_analytics(user)
    all_quizzes = quiz_attempts + ai_quiz_attempts
    perfect_quizzes = sum(
        1 for q in all_quizzes
        if float(q.get("score_percent", q.get("score_percentage", 0))) >= 100
    )
    excellent_assignments = sum(
        1 for a in assignments
        if a.get("score") is not None and float(a.get("score", 0)) >= 90
    )
    completed_roadmaps = sum(
        1 for rm in roadmaps
        if rm.get("status") == "completed" or int(rm.get("progress_percentage", 0)) == 100
    )

    return {
        "courses_enrolled": len(enrollments),
        "courses_completed": sum(
            1 for e in enrollments
            if e.get("status") == "completed" or int(e.get("progress_percentage", 0)) == 100
        ),
        "lessons_completed": sum(len(e.get("completed_lessons", [])) for e in enrollments),
        "completed_roadmaps": completed_roadmaps,
        "quizzes_completed": len(all_quizzes),
        "perfect_quizzes": perfect_quizzes,
        "excellent_assignments": excellent_assignments,
        "communities_joined": len(memberships),
        "community_posts_created": len(posts),
        "community_comments_created": len(comments),
        "mentorship_relationships": mentorship_count,
        "direct_exchanges_completed": direct_completed,
        "circular_exchanges_completed": circular_completed,
        "teaching_skills_count": len(profile.get("teaching_skills", [])),
        "longest_streak_days": analytics["learning_consistency"]["longest_streak_days"],
    }


async def evaluate_and_get_achievements(user: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate verified metrics against achievement rules and return earned + locked badges."""
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])
    definitions = await ensure_achievement_definitions()
    metrics = await _compute_user_metrics(user)

    existing_awards = await _find_all(db.user_achievements, {"user_id": user_oid}, limit=200)
    awarded_map = {a["achievement_key"]: a for a in existing_awards}
    now = datetime.now(timezone.utc)

    for defn in definitions:
        key = defn["achievement_key"]
        metric_val = metrics.get(defn["rule_metric"], 0)
        if metric_val >= defn["threshold"] and key not in awarded_map:
            award_doc = {
                "user_id": user_oid,
                "achievement_key": key,
                "title": defn["title"],
                "category": defn["category"],
                "awarded_at": now,
                "evidence_value": metric_val,
            }
            res = await db.user_achievements.insert_one(award_doc)
            award_doc["_id"] = res.inserted_id
            awarded_map[key] = award_doc
            await create_notification(
                user_id=user_oid,
                notification_type="achievement",
                title=f"Achievement Unlocked: {defn['title']}",
                message=defn["description"],
                link="/dashboard/achievements",
            )

    items: List[Dict[str, Any]] = []
    for defn in definitions:
        key = defn["achievement_key"]
        award = awarded_map.get(key)
        current_val = metrics.get(defn["rule_metric"], 0)
        awarded_at = award.get("awarded_at") if award else None
        items.append(
            {
                "achievement_key": key,
                "title": defn["title"],
                "description": defn["description"],
                "category": defn["category"],
                "badge_icon": defn.get("badge_icon", "Award"),
                "threshold": defn["threshold"],
                "current_progress": min(current_val, defn["threshold"]),
                "is_earned": award is not None,
                "awarded_at": awarded_at.isoformat() if hasattr(awarded_at, "isoformat") else awarded_at,
            }
        )

    earned_items = [i for i in items if i["is_earned"]]
    return {
        "total_count": len(items),
        "earned_count": len(earned_items),
        "items": items,
    }


async def list_public_achievement_catalog() -> List[Dict[str, Any]]:
    definitions = await ensure_achievement_definitions()
    return [
        {
            "achievement_key": d["achievement_key"],
            "title": d["title"],
            "description": d["description"],
            "category": d["category"],
            "badge_icon": d.get("badge_icon", "Award"),
            "threshold": d["threshold"],
        }
        for d in definitions
    ]
