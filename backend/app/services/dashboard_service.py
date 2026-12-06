import asyncio
from uuid import UUID
from typing import Any, Dict, List
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid

from app.services.database_service import DatabaseService
from app.services.profile_service import get_or_create_profile

DEMO_COURSE_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "demo-python-fastapi",
        "title": "Modern Python & FastAPI Backend Engineering",
        "category": "Technology",
        "difficulty": "Intermediate",
        "duration": "6 weeks",
        "instructor": "Dr. Kavya Nair",
        "description": "Design clean async REST APIs, Pydantic schemas, and MongoDB persistence.",
        "is_demo": True,
    },
    {
        "id": "demo-uiux-systems",
        "title": "Human-Centered UI/UX & Design Systems",
        "category": "Creative Arts",
        "difficulty": "Beginner",
        "duration": "4 weeks",
        "instructor": "Marcus Vance",
        "description": "Build accessible interfaces, typography hierarchies, and reusable component tokens.",
        "is_demo": True,
    },
    {
        "id": "demo-data-foundations",
        "title": "Applied Data Science & Machine Learning",
        "category": "Technology",
        "difficulty": "Intermediate",
        "duration": "8 weeks",
        "instructor": "Sana Al-Mansoor",
        "description": "Explore data wrangling, feature engineering, and model evaluation with real datasets.",
        "is_demo": True,
    },
    {
        "id": "demo-public-speaking",
        "title": "Confident Technical Communication & Storytelling",
        "category": "Professional Development",
        "difficulty": "Beginner",
        "duration": "3 weeks",
        "instructor": "Elena Rostova",
        "description": "Structure compelling presentations and lead peer learning workshops.",
        "is_demo": True,
    },
]


def _compute_profile_completion(profile: Dict[str, Any]) -> int:
    checks = [
        bool((profile.get("full_name") or "").strip()),
        bool((profile.get("biography") or "").strip()),
        bool((profile.get("country") or "").strip()),
        bool(profile.get("interests")),
        bool(profile.get("learning_goals")),
        bool(profile.get("languages")),
        bool((profile.get("availability") or {}).get("days")),
        bool((profile.get("learning_preferences") or {}).get("formats")),
    ]
    return round((sum(checks) / len(checks)) * 100)


async def _find_user_docs(collection_name: str, user_oid: UUID, limit: int = 20) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    collection = db[collection_name]
    cursor = collection.find({"user_id": user_oid})
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


async def get_dashboard_overview(user: Dict[str, Any]) -> Dict[str, Any]:
    """Assemble authenticated student's dashboard overview from MongoDB collections."""
    user_oid = parse_uuid(user["id"])
    profile, enrollment_docs, activity_docs, session_docs, notification_docs = await asyncio.gather(
        get_or_create_profile(user),
        _find_user_docs("enrollments", user_oid, limit=20),
        _find_user_docs("learning_activity", user_oid, limit=60),
        _find_user_docs("sessions", user_oid, limit=10),
        _find_user_docs("notifications", user_oid, limit=15),
    )

    enrolled_courses = [
        {
            "id": str(doc.get("_id", "")),
            "title": doc.get("title", "Untitled Course"),
            "instructor": doc.get("instructor", "SkillSwap Instructor"),
            "thumbnail": doc.get("thumbnail"),
            "progress_percent": int(doc.get("progress_percent", 0)),
            "last_accessed": doc.get("last_accessed"),
        }
        for doc in enrollment_docs
    ]

    total_hours = round(sum(float(doc.get("hours", 0.0)) for doc in activity_docs), 1)
    completed_activities = sum(1 for doc in activity_docs if doc.get("completed", True))

    learning_goals = profile.get("learning_goals", [])
    teaching_skills = profile.get("teaching_skills", [])

    roadmap = None
    if learning_goals:
        primary_goal = learning_goals[0]
        roadmap = {
            "current_goal": primary_goal.get("skill_name", ""),
            "current_proficiency": primary_goal.get("current_proficiency", "Beginner"),
            "target_proficiency": primary_goal.get("target_proficiency", "Intermediate"),
            "priority": primary_goal.get("priority", "Medium"),
            "next_milestone": (
                primary_goal.get("description")
                or f"Complete foundational practice toward {primary_goal.get('target_proficiency', 'Intermediate')} level"
            ),
        }

    upcoming_sessions = [
        {
            "id": str(doc.get("_id", "")),
            "title": doc.get("title", "Learning Session"),
            "session_type": doc.get("session_type", "Mentorship"),
            "participant": doc.get("participant", "Peer / Mentor"),
            "date_label": doc.get("date_label", ""),
            "time_label": doc.get("time_label", ""),
            "status": doc.get("status", "Scheduled"),
        }
        for doc in session_docs
    ]

    notifications = [
        {
            "id": str(doc.get("_id", "")),
            "title": doc.get("title", "Notification"),
            "message": doc.get("message", ""),
            "created_at": doc.get("created_at"),
            "is_read": bool(doc.get("is_read", False)),
        }
        for doc in notification_docs
    ]
    unread_count = sum(1 for n in notifications if not n["is_read"])

    return {
        "user_id": user["id"],
        "full_name": profile.get("full_name") or user.get("full_name", ""),
        "profile_image": profile.get("profile_image") or user.get("profile_image"),
        "onboarding_completed": bool(profile.get("onboarding_completed", False)),
        "profile_completion": _compute_profile_completion(profile),
        "stats": {
            "enrolled_courses": len(enrolled_courses),
            "learning_hours": total_hours,
            "skills_developing": len(learning_goals),
            "completed_activities": completed_activities,
            "has_activity_data": len(activity_docs) > 0,
        },
        "enrolled_courses": enrolled_courses,
        "teaching_skills": teaching_skills,
        "learning_goals": learning_goals,
        "roadmap": roadmap,
        "upcoming_sessions": upcoming_sessions,
        "notifications": notifications,
        "unread_notifications_count": unread_count,
    }


async def get_dashboard_activity(user: Dict[str, Any]) -> Dict[str, Any]:
    """Return weekly learning activity hours for the authenticated user."""
    user_oid = parse_uuid(user["id"])
    activity_docs = await _find_user_docs("learning_activity", user_oid, limit=60)

    if not activity_docs:
        return {
            "has_data": False,
            "total_hours": 0.0,
            "weekly_hours": [],
        }

    days_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    day_totals: Dict[str, float] = {day: 0.0 for day in days_order}

    for doc in activity_docs:
        day_label = str(doc.get("day", "")).strip()[:3].title()
        if day_label in day_totals:
            day_totals[day_label] += float(doc.get("hours", 0.0))

    weekly_hours = [{"day": day, "hours": round(day_totals[day], 1)} for day in days_order]
    total_hours = round(sum(item["hours"] for item in weekly_hours), 1)

    return {
        "has_data": True,
        "total_hours": total_hours,
        "weekly_hours": weekly_hours,
    }


async def get_dashboard_recommendations(user: Dict[str, Any]) -> Dict[str, Any]:
    """
    Return course recommendations tailored to the user's interests/goals.
    Uses clearly labeled demo catalog entries when no live courses collection exists.
    """
    profile = await get_or_create_profile(user)
    interests = {i.lower() for i in profile.get("interests", [])}

    ranked = sorted(
        DEMO_COURSE_CATALOG,
        key=lambda c: 0 if c["category"].lower() in interests else 1,
    )
    return {
        "is_demo": True,
        "courses": ranked,
    }
