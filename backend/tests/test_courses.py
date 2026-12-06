import httpx

from app.core.config import get_settings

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


async def _get_sample_skill(client: httpx.AsyncClient, query: str = "Python") -> dict:
    res = await client.get(f"/api/v1/skills/search?q={query}")
    assert res.status_code == 200
    return res.json()["data"]["items"][0]


async def _create_and_publish_course(
    client: httpx.AsyncClient,
    csrf: str,
    skill: dict,
    title: str = "Python FastAPI Bootcamp",
    publish: bool = True,
) -> dict:
    create_res = await client.post(
        "/api/v1/courses",
        headers={"X-CSRF-Token": csrf},
        json={
            "title": title,
            "short_description": "Build modern async APIs with Python and FastAPI.",
            "full_description": "A comprehensive hands-on course covering routing, Pydantic schemas, and MongoDB.",
            "skill_id": skill["skill_id"],
            "category": skill["category"],
            "difficulty": "Intermediate",
            "language": "English",
            "estimated_duration": "6 weeks",
            "is_free": True,
            "sections": [
                {
                    "title": "Getting Started",
                    "lessons": [
                        {
                            "lesson_id": "lesson-1",
                            "title": "Introduction to FastAPI",
                            "content_type": "text",
                            "text_content": "Welcome to FastAPI.",
                            "duration_minutes": 15,
                        },
                        {
                            "lesson_id": "lesson-2",
                            "title": "Async Endpoints",
                            "content_type": "text",
                            "text_content": "Building async routes.",
                            "duration_minutes": 20,
                        },
                    ],
                }
            ],
        },
    )
    assert create_res.status_code == 201
    course = create_res.json()["data"]

    if publish:
        pub_res = await client.post(
            f"/api/v1/courses/{course['course_id']}/submit",
            headers={"X-CSRF-Token": csrf},
            json={"action": "publish"},
        )
        assert pub_res.status_code == 200
        course = pub_res.json()["data"]
    return course


async def test_1_empty_marketplace_state(async_client: httpx.AsyncClient):
    res = await async_client.get("/api/v1/courses")
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["total"] == 0
    assert data["items"] == []


async def test_2_course_creation_and_validation(async_client: httpx.AsyncClient):
    instructor = await _register_user(async_client, "Dr. Kavya", "kavya@example.com")
    skill = await _get_sample_skill(async_client, "Python")

    # Invalid short title rejected
    bad_res = await async_client.post(
        "/api/v1/courses",
        headers={"X-CSRF-Token": instructor["csrf"]},
        json={
            "title": "Py",
            "short_description": "Too short title.",
            "full_description": "This description is long enough for validation.",
            "skill_id": skill["skill_id"],
            "category": skill["category"],
        },
    )
    assert bad_res.status_code == 422

    course = await _create_and_publish_course(async_client, instructor["csrf"], skill, publish=False)
    assert course["status"] == "draft"
    assert course["skill_id"] == skill["skill_id"]
    assert course["lesson_count"] == 2


async def test_3_draft_visibility_and_publishing_workflow(async_client: httpx.AsyncClient):
    instructor = await _register_user(async_client, "Instructor", "inst@example.com")
    skill = await _get_sample_skill(async_client, "Guitar")
    draft = await _create_and_publish_course(
        async_client, instructor["csrf"], skill, title="Acoustic Guitar Essentials", publish=False
    )

    # Draft is hidden from public catalog and unauthenticated detail view
    async_client.cookies.clear()
    assert (await async_client.get("/api/v1/courses")).json()["data"]["total"] == 0
    assert (await async_client.get(f"/api/v1/courses/{draft['course_id']}")).status_code == 404

    # Another user cannot see or publish the draft
    other = await _register_user(async_client, "Other", "other@example.com")
    assert (await async_client.get(f"/api/v1/courses/{draft['course_id']}")).status_code == 404
    pub_forbidden = await async_client.post(
        f"/api/v1/courses/{draft['course_id']}/submit",
        headers={"X-CSRF-Token": other["csrf"]},
        json={"action": "publish"},
    )
    assert pub_forbidden.status_code == 403

    # Instructor publishes -> visible in catalog and detail
    async_client.cookies.clear()
    login_res = await async_client.post(
        "/api/v1/auth/login",
        json={"email": "inst@example.com", "password": STRONG_PW},
    )
    login_csrf = login_res.cookies.get(get_settings().CSRF_COOKIE_NAME)
    pub_ok = await async_client.post(
        f"/api/v1/courses/{draft['course_id']}/submit",
        headers={"X-CSRF-Token": login_csrf},
        json={"action": "publish"},
    )
    assert pub_ok.status_code == 200
    assert pub_ok.json()["data"]["status"] == "published"

    async_client.cookies.clear()
    assert (await async_client.get("/api/v1/courses")).json()["data"]["total"] == 1
    assert (await async_client.get(f"/api/v1/courses/{draft['course_id']}")).status_code == 200


async def test_4_search_and_filters(async_client: httpx.AsyncClient):
    inst = await _register_user(async_client, "Inst", "inst2@example.com")
    py_skill = await _get_sample_skill(async_client, "Python")
    cook_skill = await _get_sample_skill(async_client, "Cooking")

    await _create_and_publish_course(async_client, inst["csrf"], py_skill, title="Python Backend Mastery")
    await _create_and_publish_course(async_client, inst["csrf"], cook_skill, title="Everyday Home Cooking")

    search_res = await async_client.get("/api/v1/courses?q=cooking")
    assert search_res.status_code == 200
    assert search_res.json()["data"]["total"] == 1
    assert search_res.json()["data"]["items"][0]["title"] == "Everyday Home Cooking"

    cat_res = await async_client.get("/api/v1/courses?category=Technology")
    assert cat_res.status_code == 200
    assert cat_res.json()["data"]["total"] == 1


async def test_5_course_ownership_protection(async_client: httpx.AsyncClient):
    inst = await _register_user(async_client, "Owner", "owner@example.com")
    skill = await _get_sample_skill(async_client, "Python")
    course = await _create_and_publish_course(async_client, inst["csrf"], skill)
    async_client.cookies.clear()

    intruder = await _register_user(async_client, "Intruder", "intruder@example.com")
    edit_res = await async_client.put(
        f"/api/v1/courses/{course['course_id']}",
        headers={"X-CSRF-Token": intruder["csrf"]},
        json={"title": "Hacked Title"},
    )
    assert edit_res.status_code == 403

    del_res = await async_client.delete(
        f"/api/v1/courses/{course['course_id']}",
        headers={"X-CSRF-Token": intruder["csrf"]},
    )
    assert del_res.status_code == 403


async def test_6_enrollment_auth_duplicate_prevention_and_isolation(async_client: httpx.AsyncClient):
    inst = await _register_user(async_client, "Inst", "inst3@example.com")
    skill = await _get_sample_skill(async_client, "Python")
    draft = await _create_and_publish_course(async_client, inst["csrf"], skill, title="Draft Course", publish=False)
    pub = await _create_and_publish_course(async_client, inst["csrf"], skill, title="Live Course", publish=True)
    async_client.cookies.clear()

    # Unauthenticated enroll rejected
    assert (await async_client.post(f"/api/v1/courses/{pub['course_id']}/enroll")).status_code == 401

    student_a = await _register_user(async_client, "Student A", "sa@example.com")
    # Draft enroll rejected
    assert (
        await async_client.post(
            f"/api/v1/courses/{draft['course_id']}/enroll",
            headers={"X-CSRF-Token": student_a["csrf"]},
        )
    ).status_code == 400

    # Enroll succeeds
    enroll_res = await async_client.post(
        f"/api/v1/courses/{pub['course_id']}/enroll",
        headers={"X-CSRF-Token": student_a["csrf"]},
    )
    assert enroll_res.status_code == 201
    enrollment_id = enroll_res.json()["data"]["enrollment_id"]

    # Duplicate enroll rejected
    dup_res = await async_client.post(
        f"/api/v1/courses/{pub['course_id']}/enroll",
        headers={"X-CSRF-Token": student_a["csrf"]},
    )
    assert dup_res.status_code == 409
    assert dup_res.json()["error"]["code"] == "ALREADY_ENROLLED"

    # Student B cannot view Student A's enrollment
    async_client.cookies.clear()
    await _register_user(async_client, "Student B", "sb@example.com")
    assert (await async_client.get(f"/api/v1/enrollments/{enrollment_id}")).status_code == 403


async def test_7_lesson_access_and_progress_calculation(async_client: httpx.AsyncClient):
    inst = await _register_user(async_client, "Inst", "inst4@example.com")
    skill = await _get_sample_skill(async_client, "Python")
    course = await _create_and_publish_course(async_client, inst["csrf"], skill)
    async_client.cookies.clear()

    student = await _register_user(async_client, "Learner", "l1@example.com")
    # Not enrolled -> cannot access curriculum
    assert (await async_client.get(f"/api/v1/courses/{course['course_id']}/curriculum")).status_code == 403

    await async_client.post(
        f"/api/v1/courses/{course['course_id']}/enroll",
        headers={"X-CSRF-Token": student["csrf"]},
    )
    curr = await async_client.get(f"/api/v1/courses/{course['course_id']}/curriculum")
    assert curr.status_code == 200
    assert len(curr.json()["data"]["sections"][0]["lessons"]) == 2

    # Complete 1 of 2 lessons -> 50%
    p1 = await async_client.post(
        "/api/v1/lessons/lesson-1/complete",
        headers={"X-CSRF-Token": student["csrf"]},
        json={"course_id": course["course_id"]},
    )
    assert p1.status_code == 200
    assert p1.json()["data"]["progress_percentage"] == 50

    # Complete 2 of 2 lessons -> 100% completed
    p2 = await async_client.post(
        "/api/v1/lessons/lesson-2/complete",
        headers={"X-CSRF-Token": student["csrf"]},
        json={"course_id": course["course_id"]},
    )
    assert p2.status_code == 200
    assert p2.json()["data"]["progress_percentage"] == 100
    assert p2.json()["data"]["status"] == "completed"


async def test_8_quiz_answer_protection_and_grading(async_client: httpx.AsyncClient):
    inst = await _register_user(async_client, "Inst", "inst5@example.com")
    skill = await _get_sample_skill(async_client, "Python")
    course = await _create_and_publish_course(async_client, inst["csrf"], skill)

    quiz_res = await async_client.post(
        f"/api/v1/courses/{course['course_id']}/quizzes",
        headers={"X-CSRF-Token": inst["csrf"]},
        json={
            "title": "Module 1 Quiz",
            "pass_score": 50,
            "questions": [
                {
                    "question_id": "q1",
                    "question_type": "multiple_choice",
                    "prompt": "FastAPI is built on?",
                    "options": ["Starlette", "Django", "Flask"],
                    "correct_answers": ["Starlette"],
                    "explanation": "FastAPI uses Starlette for ASGI.",
                },
                {
                    "question_id": "q2",
                    "question_type": "true_false",
                    "prompt": "Pydantic validates data.",
                    "options": ["True", "False"],
                    "correct_answers": ["True"],
                    "explanation": "Pydantic handles schema validation.",
                },
            ],
        },
    )
    assert quiz_res.status_code == 201
    quiz_id = quiz_res.json()["data"]["quiz_id"]
    async_client.cookies.clear()

    student = await _register_user(async_client, "Quiz Student", "qs@example.com")
    await async_client.post(
        f"/api/v1/courses/{course['course_id']}/enroll",
        headers={"X-CSRF-Token": student["csrf"]},
    )

    # Answers must NOT be exposed before submission
    fetched = await async_client.get(f"/api/v1/courses/{course['course_id']}/quizzes")
    assert fetched.status_code == 200
    q_obj = fetched.json()["data"][0]["questions"][0]
    assert "correct_answers" not in q_obj
    assert "explanation" not in q_obj

    # Submit 1/2 -> 50% passed
    sub = await async_client.post(
        f"/api/v1/quizzes/{quiz_id}/submit",
        headers={"X-CSRF-Token": student["csrf"]},
        json={"answers": {"q1": "Starlette", "q2": "False"}},
    )
    assert sub.status_code == 200
    result = sub.json()["data"]
    assert result["score_percent"] == 50
    assert result["passed"] is True
    assert "q1" in result["explanations"]


async def test_9_assignment_submission_and_validation(async_client: httpx.AsyncClient):
    inst = await _register_user(async_client, "Inst", "inst6@example.com")
    skill = await _get_sample_skill(async_client, "Python")
    course = await _create_and_publish_course(async_client, inst["csrf"], skill)

    assign_res = await async_client.post(
        "/api/v1/assignments",
        headers={"X-CSRF-Token": inst["csrf"]},
        json={
            "course_id": course["course_id"],
            "title": "Build a Health Endpoint",
            "instructions": "Submit your API summary or PDF report.",
            "accepted_file_types": [".pdf", ".txt"],
            "max_file_size_mb": 5,
        },
    )
    assert assign_res.status_code == 201
    assignment_id = assign_res.json()["data"]["assignment_id"]
    async_client.cookies.clear()

    student = await _register_user(async_client, "Assign Student", "as@example.com")
    await async_client.post(
        f"/api/v1/courses/{course['course_id']}/enroll",
        headers={"X-CSRF-Token": student["csrf"]},
    )

    # Disallowed file type rejected
    bad_file = await async_client.post(
        f"/api/v1/assignments/{assignment_id}/submit",
        headers={"X-CSRF-Token": student["csrf"]},
        json={"file_name": "malware.exe", "file_size_bytes": 1000},
    )
    assert bad_file.status_code == 422

    # Valid submission succeeds
    ok_sub = await async_client.post(
        f"/api/v1/assignments/{assignment_id}/submit",
        headers={"X-CSRF-Token": student["csrf"]},
        json={"text_response": "Implemented /api/v1/health.", "file_name": "report.pdf", "file_size_bytes": 2048},
    )
    assert ok_sub.status_code == 200
    assert ok_sub.json()["data"]["status"] == "submitted"


async def test_10_reviews_and_instructor_overview(async_client: httpx.AsyncClient):
    inst = await _register_user(async_client, "Inst", "inst7@example.com")
    skill = await _get_sample_skill(async_client, "Python")
    course = await _create_and_publish_course(async_client, inst["csrf"], skill)
    async_client.cookies.clear()

    # Non-enrolled user cannot review
    outsider = await _register_user(async_client, "Outsider", "out@example.com")
    no_rev = await async_client.post(
        f"/api/v1/courses/{course['course_id']}/reviews",
        headers={"X-CSRF-Token": outsider["csrf"]},
        json={"rating": 5, "comment": "Looks great!"},
    )
    assert no_rev.status_code == 403

    # Enroll -> review succeeds -> duplicate review rejected
    await async_client.post(
        f"/api/v1/courses/{course['course_id']}/enroll",
        headers={"X-CSRF-Token": outsider["csrf"]},
    )
    ok_rev = await async_client.post(
        f"/api/v1/courses/{course['course_id']}/reviews",
        headers={"X-CSRF-Token": outsider["csrf"]},
        json={"rating": 5, "comment": "Very clear and practical lessons."},
    )
    assert ok_rev.status_code == 201

    dup_rev = await async_client.post(
        f"/api/v1/courses/{course['course_id']}/reviews",
        headers={"X-CSRF-Token": outsider["csrf"]},
        json={"rating": 4, "comment": "Duplicate review attempt."},
    )
    assert dup_rev.status_code == 409

    # Instructor overview reflects real course & enrollment stats
    async_client.cookies.clear()
    await async_client.post(
        "/api/v1/auth/login",
        json={"email": "inst7@example.com", "password": STRONG_PW},
    )
    overview = (await async_client.get("/api/v1/instructor/overview")).json()["data"]
    assert overview["total_courses"] == 1
    assert overview["published_courses"] == 1
    assert overview["total_enrollments"] == 1
