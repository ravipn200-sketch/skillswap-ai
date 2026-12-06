from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
from app.core.config import get_settings
from app.services.learning_activity_service import record_learning_activity


async def _register_and_login(async_client, email: str, name: str):
    res = await async_client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": "Password123!", "confirm_password": "Password123!"},
    )
    assert res.status_code in (200, 201)
    async_client.cookies.clear()
    login = await async_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert login.status_code == 200
    data = login.json()["data"]
    csrf = login.cookies.get(get_settings().CSRF_COOKIE_NAME, "")
    headers = {"X-CSRF-Token": csrf} if csrf else {}
    return data["user"], headers, dict(login.cookies)


async def test_empty_progress_dashboard_and_analytics(async_client):
    unauth = await async_client.get("/api/v1/progress/overview")
    assert unauth.status_code == 401

    _, headers, cookies = await _register_and_login(async_client, "prog_empty@test.com", "Empty Learner")
    overview = await async_client.get("/api/v1/progress/overview", cookies=cookies, headers=headers)
    assert overview.status_code == 200
    d = overview.json()["data"]
    assert d["courses_enrolled"] == 0
    assert d["courses_completed"] == 0
    assert d["lessons_completed"] == 0
    assert d["learning_hours"] == 0.0
    assert d["achievements_earned"] == 0
    assert d["certificates_issued"] == 0

    analytics = await async_client.get("/api/v1/progress/analytics", cookies=cookies, headers=headers)
    assert analytics.status_code == 200
    ad = analytics.json()["data"]
    assert ad["course_completion_rate"] == 0.0
    assert ad["daily_activity"] == []
    assert ad["learning_consistency"]["current_streak_days"] == 0


async def test_populated_progress_course_completion_dedup_and_isolation(async_client, isolated_test_db):
    user_a, headers_a, cookies_a = await _register_and_login(async_client, "prog_a@test.com", "Alice Learner")
    user_b, headers_b, cookies_b = await _register_and_login(async_client, "prog_b@test.com", "Bob Learner")

    skill_id = uuid4()
    await isolated_test_db.skills.insert_one({"_id": skill_id, "name": "Python", "normalized_name": "python"})

    course_id = uuid4()
    await isolated_test_db.courses.insert_one(
        {
            "_id": course_id,
            "title": "Python Mastery",
            "instructor_id": UUID(user_b["id"]),
            "skill_id": skill_id,
            "status": "published",
            "is_published": True,
            "sections": [
                {
                    "section_id": "sec1",
                    "title": "Basics",
                    "lessons": [
                        {"lesson_id": "l1", "title": "Intro"},
                        {"lesson_id": "l2", "title": "Loops"},
                    ],
                }
            ],
        }
    )

    # Enroll via API
    enr_res = await async_client.post(f"/api/v1/courses/{course_id}/enroll", cookies=cookies_a, headers=headers_a)
    assert enr_res.status_code in (200, 201)

    # Complete lesson 1 twice -> should deduplicate learning_activity
    c1 = await async_client.post(f"/api/v1/lessons/l1/complete", json={"course_id": str(course_id)}, cookies=cookies_a, headers=headers_a)
    assert c1.status_code == 200
    c1_dup = await async_client.post(f"/api/v1/lessons/l1/complete", json={"course_id": str(course_id)}, cookies=cookies_a, headers=headers_a)
    assert c1_dup.status_code == 200

    # Record another trusted activity on an earlier day for streak calculation
    yesterday = datetime.now(timezone.utc) - timedelta(days=1)
    await record_learning_activity(
        user_id=user_a["id"],
        activity_type="learning_practice_completed",
        entity_type="practice",
        entity_id="p1",
        skill_id=str(skill_id),
        duration_minutes=45,
        occurred_at=yesterday,
    )

    overview_a = await async_client.get("/api/v1/progress/overview", cookies=cookies_a, headers=headers_a)
    assert overview_a.status_code == 200
    oa = overview_a.json()["data"]
    assert oa["courses_enrolled"] == 1
    assert oa["courses_completed"] == 0
    assert oa["lessons_completed"] == 1
    assert oa["learning_minutes"] == 60  # 15 (lesson 1 deduplicated) + 45 (practice)

    courses_a = await async_client.get("/api/v1/progress/courses", cookies=cookies_a, headers=headers_a)
    assert courses_a.status_code == 200
    ca = courses_a.json()["data"]
    assert len(ca) == 1
    assert ca[0]["completion_percentage"] == 50

    analytics_a = await async_client.get("/api/v1/progress/analytics", cookies=cookies_a, headers=headers_a)
    aa = analytics_a.json()["data"]
    assert aa["total_learning_minutes"] == 60
    assert aa["learning_consistency"]["longest_streak_days"] == 2
    assert len(aa["daily_activity"]) == 2

    # Cross-user isolation: User B sees 0
    overview_b = await async_client.get("/api/v1/progress/overview", cookies=cookies_b, headers=headers_b)
    ob = overview_b.json()["data"]
    assert ob["courses_enrolled"] == 0
    assert ob["lessons_completed"] == 0
    assert ob["learning_minutes"] == 0


async def test_self_reported_proficiency_separation(async_client, isolated_test_db):
    user, headers, cookies = await _register_and_login(async_client, "prof_sep@test.com", "Prof Learner")
    skill_id = uuid4()
    await isolated_test_db.skills.insert_one({"_id": skill_id, "name": "Figma", "normalized_name": "figma"})

    upd = await async_client.put(
        "/api/v1/progress/skills",
        json={
            "skill_id": str(skill_id),
            "current_proficiency": "advanced",
            "target_proficiency": "expert",
            "notes": "Built 3 UI prototypes",
        },
        cookies=cookies,
        headers=headers,
    )
    assert upd.status_code == 200
    item = upd.json()["data"]
    assert item["current_self_reported_proficiency"] == "advanced"
    # Assessment-supported proficiency remains None without verified assessments
    assert item["assessment_supported_proficiency"] is None
