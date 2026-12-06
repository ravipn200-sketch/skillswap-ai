from datetime import datetime, timezone

import httpx
from uuid import UUID, uuid4

from app.core.config import get_settings
from app.db.repositories import PostgresDatabaseAdapter

STRONG_PW = "SkillSwap@2026"


async def _register_user(client: httpx.AsyncClient, name: str, email: str) -> dict:
    res = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": STRONG_PW,
            "confirm_password": STRONG_PW,
        },
    )
    assert res.status_code == 201
    settings = get_settings()
    return {
        "user": res.json()["data"]["user"],
        "csrf": res.cookies.get(settings.CSRF_COOKIE_NAME),
    }


async def test_dashboard_unauthenticated_rejected(async_client: httpx.AsyncClient):
    assert (await async_client.get("/api/v1/dashboard/overview")).status_code == 401
    assert (await async_client.get("/api/v1/dashboard/activity")).status_code == 401
    assert (await async_client.get("/api/v1/dashboard/recommendations")).status_code == 401


async def test_dashboard_empty_state_for_new_user(async_client: httpx.AsyncClient):
    await _register_user(async_client, "New Student", "newstudent@example.com")

    overview_res = await async_client.get("/api/v1/dashboard/overview")
    assert overview_res.status_code == 200
    overview = overview_res.json()["data"]
    assert overview["full_name"] == "New Student"
    assert overview["stats"]["enrolled_courses"] == 0
    assert overview["stats"]["learning_hours"] == 0.0
    assert overview["stats"]["has_activity_data"] is False
    assert overview["enrolled_courses"] == []
    assert overview["upcoming_sessions"] == []
    assert overview["notifications"] == []
    assert overview["unread_notifications_count"] == 0
    assert overview["roadmap"] is None

    activity_res = await async_client.get("/api/v1/dashboard/activity")
    assert activity_res.status_code == 200
    assert activity_res.json()["data"]["has_data"] is False
    assert activity_res.json()["data"]["weekly_hours"] == []

    rec_res = await async_client.get("/api/v1/dashboard/recommendations")
    assert rec_res.status_code == 200
    assert rec_res.json()["data"]["is_demo"] is True
    assert len(rec_res.json()["data"]["courses"]) >= 1


async def test_dashboard_populated_data_and_cross_user_isolation(
    async_client: httpx.AsyncClient, isolated_test_db: PostgresDatabaseAdapter
):
    user_a = await _register_user(async_client, "Ananya Rao", "ananya@example.com")
    user_a_oid = UUID(user_a["user"]["id"])

    await async_client.put(
        "/api/v1/profile",
        headers={"X-CSRF-Token": user_a["csrf"]},
        json={
            "biography": "Learning Python and UI/UX.",
            "country": "India",
            "interests": ["Technology", "Creative Arts"],
            "teaching_skills": [
                {
                    "skill_name": "SQL",
                    "category": "Technology",
                    "description": "Queries",
                    "proficiency_level": "Advanced",
                    "teaching_experience": "2 years",
                    "willing_to_teach_levels": ["Beginner"],
                }
            ],
            "learning_goals": [
                {
                    "skill_name": "UI/UX Design",
                    "current_proficiency": "Beginner",
                    "target_proficiency": "Intermediate",
                    "priority": "High",
                    "description": "Build accessible component systems",
                    "preferred_duration": "4-8 weeks",
                }
            ],
        },
    )

    dummy_course_id = uuid4()
    await isolated_test_db.courses.insert_one(
        {
            "_id": dummy_course_id,
            "title": "Design Systems 101",
            "slug": "design-systems-101",
            "instructor_id": user_a_oid,
            "status": "published",
            "is_published": True,
        }
    )
    await isolated_test_db.enrollments.insert_one(
        {
            "user_id": user_a_oid,
            "course_id": dummy_course_id,
            "title": "Design Systems 101",
            "instructor": "Marcus Vance",
            "progress_percent": 45,
            "last_accessed": datetime.now(timezone.utc),
        }
    )
    await isolated_test_db.learning_activity.insert_one(
        {"user_id": user_a_oid, "day": "Mon", "hours": 2.5, "completed": True}
    )
    await isolated_test_db.sessions.insert_one(
        {
            "user_id": user_a_oid,
            "title": "UI/UX Portfolio Review",
            "session_type": "Mentorship",
            "participant": "Marcus Vance",
            "date_label": "Dec 8, 2026",
            "time_label": "6:00 PM IST",
            "status": "Confirmed",
        }
    )
    await isolated_test_db.notifications.insert_one(
        {
            "user_id": user_a_oid,
            "title": "Session Confirmed",
            "message": "Your mentorship session is scheduled.",
            "created_at": datetime.now(timezone.utc),
            "is_read": False,
        }
    )

    overview = (await async_client.get("/api/v1/dashboard/overview")).json()["data"]
    assert overview["stats"]["enrolled_courses"] == 1
    assert overview["stats"]["learning_hours"] == 2.5
    assert overview["stats"]["skills_developing"] == 1
    assert overview["stats"]["completed_activities"] == 1
    assert overview["stats"]["has_activity_data"] is True
    assert overview["roadmap"]["current_goal"] == "UI/UX Design"
    assert len(overview["upcoming_sessions"]) == 1
    assert overview["unread_notifications_count"] == 1

    activity = (await async_client.get("/api/v1/dashboard/activity")).json()["data"]
    assert activity["has_data"] is True
    assert activity["total_hours"] == 2.5

    # Register User B and verify complete isolation from User A's records
    async_client.cookies.clear()
    await _register_user(async_client, "User B", "userb@example.com")
    b_overview = (await async_client.get("/api/v1/dashboard/overview")).json()["data"]
    assert b_overview["stats"]["enrolled_courses"] == 0
    assert b_overview["stats"]["learning_hours"] == 0.0
    assert b_overview["teaching_skills"] == []
    assert b_overview["learning_goals"] == []
    assert b_overview["upcoming_sessions"] == []
    assert b_overview["notifications"] == []
