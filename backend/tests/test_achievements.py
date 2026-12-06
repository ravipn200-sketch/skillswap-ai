from uuid import UUID, uuid4
from app.core.config import get_settings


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
    data = login.json()["data"]
    csrf = login.cookies.get(get_settings().CSRF_COOKIE_NAME, "")
    headers = {"X-CSRF-Token": csrf} if csrf else {}
    return data["user"], headers, dict(login.cookies)


async def test_achievement_eligibility_locked_and_deduplication(async_client, isolated_test_db):
    user, headers, cookies = await _register_and_login(async_client, "ach_user@test.com", "Badge Hunter")

    # Initially all achievements are locked
    res_empty = await async_client.get("/api/v1/achievements/mine", cookies=cookies, headers=headers)
    assert res_empty.status_code == 200
    d_empty = res_empty.json()["data"]
    assert d_empty["earned_count"] == 0
    assert d_empty["total_count"] >= 15
    assert all(not item["is_earned"] for item in d_empty["items"])

    # Enroll and complete a 1-lesson course + pass quiz with 100%
    skill_id = uuid4()
    await isolated_test_db.skills.insert_one({"_id": skill_id, "name": "SQL", "normalized_name": "sql"})
    course_id = uuid4()
    await isolated_test_db.courses.insert_one(
        {
            "_id": course_id,
            "title": "SQL Foundations",
            "instructor_id": uuid4(),
            "skill_id": skill_id,
            "status": "published",
            "is_published": True,
            "sections": [{"section_id": "s1", "title": "S1", "lessons": [{"lesson_id": "l1", "title": "Select"}]}],
        }
    )

    enr = await async_client.post(f"/api/v1/courses/{course_id}/enroll", cookies=cookies, headers=headers)
    assert enr.status_code in (200, 201)
    comp = await async_client.post(f"/api/v1/lessons/l1/complete", json={"course_id": str(course_id)}, cookies=cookies, headers=headers)
    assert comp.status_code == 200

    # Evaluate achievements twice -> no duplicate user_achievements records
    res1 = await async_client.get("/api/v1/achievements/mine", cookies=cookies, headers=headers)
    assert res1.status_code == 200
    d1 = res1.json()["data"]
    earned_keys = {i["achievement_key"] for i in d1["items"] if i["is_earned"]}
    assert "first_course_enrolled" in earned_keys
    assert "first_course_completed" in earned_keys
    assert "five_courses_completed" not in earned_keys  # remains locked

    res2 = await async_client.get("/api/v1/achievements/mine", cookies=cookies, headers=headers)
    assert res2.status_code == 200
    d2 = res2.json()["data"]
    assert d2["earned_count"] == d1["earned_count"]
