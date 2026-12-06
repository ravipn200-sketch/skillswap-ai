import json
import httpx

from app.core.config import get_settings
from app.services.ai_provider import BaseAIProvider

STRONG_PW = "SkillSwap@2026"


class MockAIProvider(BaseAIProvider):
    """Deterministic AI provider double for testing without external API calls."""

    def __init__(self, mode: str = "chat") -> None:
        self.mode = mode

    async def generate_chat(self, messages, temperature=0.5, max_tokens=900):
        if self.mode == "roadmap":
            payload = {
                "milestones": [
                    {
                        "title": "Camera & Exposure Basics",
                        "description": "Understand shutter speed, aperture, and ISO.",
                        "learning_objectives": ["Balance exposure triangle"],
                        "prerequisites": [],
                        "estimated_duration": "1 week",
                        "recommended_lessons": ["Exposure Triangle 101"],
                        "practice_tasks": ["Shoot 10 manual-mode photos"],
                        "project": "Outdoor light series",
                        "completion_criteria": "3 balanced exposures",
                    },
                    {
                        "title": "Composition & Natural Light",
                        "description": "Frame subjects using rule of thirds and golden hour.",
                        "learning_objectives": ["Use leading lines"],
                        "prerequisites": ["Camera & Exposure Basics"],
                        "estimated_duration": "2 weeks",
                        "recommended_lessons": ["Framing & Light"],
                        "practice_tasks": ["Portrait lighting study"],
                        "project": "5-photo story",
                        "completion_criteria": "Complete story critique",
                    },
                ]
            }
            return {
                "content": json.dumps(payload),
                "model": "mock-gpt",
                "token_usage": {"prompt_tokens": 50, "completion_tokens": 120, "total_tokens": 170},
            }

        if self.mode == "quiz":
            payload = {
                "title": "Photography Lighting Quiz",
                "instructions": "Select the best answer for each question.",
                "questions": [
                    {
                        "question_type": "multiple_choice",
                        "prompt": "Which setting controls motion blur?",
                        "options": ["Shutter speed", "ISO", "White balance"],
                        "correct_answers": ["Shutter speed"],
                        "explanation": "Faster shutter speeds freeze motion.",
                    },
                    {
                        "question_type": "true_false",
                        "prompt": "Lower ISO produces less digital noise.",
                        "options": ["True", "False"],
                        "correct_answers": ["True"],
                        "explanation": "Base ISO yields the cleanest image.",
                    },
                ],
            }
            return {
                "content": json.dumps(payload),
                "model": "mock-gpt",
                "token_usage": {"prompt_tokens": 40, "completion_tokens": 100, "total_tokens": 140},
            }

        last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        return {
            "content": f"Here is a beginner-friendly explanation for: {last_user}",
            "model": "mock-gpt",
            "token_usage": {"prompt_tokens": 30, "completion_tokens": 25, "total_tokens": 55},
        }


async def _register(client: httpx.AsyncClient, name: str, email: str) -> dict:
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
    return {
        "user": res.json()["data"]["user"],
        "csrf": res.cookies.get(get_settings().CSRF_COOKIE_NAME),
    }


async def test_1_ai_status_unconfigured_returns_503_on_generate(
    async_client: httpx.AsyncClient, monkeypatch
):
    monkeypatch.setattr(get_settings(), "AI_API_KEY", "")
    session = await _register(async_client, "AI User", "ai1@example.com")

    status_res = await async_client.get("/api/v1/ai/status")
    assert status_res.status_code == 200
    assert status_res.json()["data"]["configured"] is False

    conv = await async_client.post(
        "/api/v1/ai/conversations",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"title": "Test Chat"},
    )
    conv_id = conv.json()["data"]["conversation_id"]

    msg_res = await async_client.post(
        f"/api/v1/ai/conversations/{conv_id}/messages",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"content": "Explain Python decorators"},
    )
    assert msg_res.status_code == 503
    assert msg_res.json()["error"]["code"] == "AI_PROVIDER_NOT_CONFIGURED"


async def test_2_tutor_conversations_messages_and_cross_user_isolation(
    async_client: httpx.AsyncClient, monkeypatch
):
    monkeypatch.setattr("app.services.ai_service.get_ai_provider", lambda: MockAIProvider("chat"))
    user_a = await _register(async_client, "User A", "aia@example.com")

    c_res = await async_client.post(
        "/api/v1/ai/conversations",
        headers={"X-CSRF-Token": user_a["csrf"]},
        json={"title": "Python Session", "learning_context": "Beginner Python"},
    )
    assert c_res.status_code == 201
    conv_id = c_res.json()["data"]["conversation_id"]

    m_res = await async_client.post(
        f"/api/v1/ai/conversations/{conv_id}/messages",
        headers={"X-CSRF-Token": user_a["csrf"]},
        json={"content": "What is a list?", "teaching_style": "beginner_friendly", "language": "English"},
    )
    assert m_res.status_code == 200
    assert "assistant_message" in m_res.json()["data"]

    # Rename conversation
    ren_res = await async_client.patch(
        f"/api/v1/ai/conversations/{conv_id}",
        headers={"X-CSRF-Token": user_a["csrf"]},
        json={"title": "Renamed Python Session"},
    )
    assert ren_res.status_code == 200
    assert ren_res.json()["data"]["title"] == "Renamed Python Session"

    # Cross-user isolation: User B cannot read or delete User A's conversation
    async_client.cookies.clear()
    user_b = await _register(async_client, "User B", "aib@example.com")
    assert (await async_client.get(f"/api/v1/ai/conversations/{conv_id}/messages")).status_code == 403
    assert (
        await async_client.delete(
            f"/api/v1/ai/conversations/{conv_id}",
            headers={"X-CSRF-Token": user_b["csrf"]},
        )
    ).status_code == 403


async def test_3_personalized_roadmap_generation_save_edit_and_progress(
    async_client: httpx.AsyncClient, monkeypatch
):
    monkeypatch.setattr("app.services.ai_service.get_ai_provider", lambda: MockAIProvider("roadmap"))
    session = await _register(async_client, "Photo Learner", "photo@example.com")

    gen_res = await async_client.post(
        "/api/v1/ai/roadmap/generate",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "skill_name": "Photography",
            "current_level": "Beginner",
            "target_level": "Intermediate",
            "weekly_hours": 5,
            "estimated_duration": "6 weeks",
        },
    )
    assert gen_res.status_code == 200
    proposal = gen_res.json()["data"]
    assert len(proposal["milestones"]) == 2
    assert proposal["milestones"][0]["status"] == "pending"

    # Save roadmap
    save_res = await async_client.post(
        "/api/v1/roadmaps",
        headers={"X-CSRF-Token": session["csrf"]},
        json=proposal,
    )
    assert save_res.status_code == 201
    roadmap = save_res.json()["data"]
    assert roadmap["progress_percentage"] == 0

    # Mark 1 of 2 milestones completed -> 50%
    edited_milestones = list(roadmap["milestones"])
    edited_milestones[0]["status"] = "completed"
    upd_res = await async_client.put(
        f"/api/v1/roadmaps/{roadmap['roadmap_id']}",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"milestones": edited_milestones},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["data"]["progress_percentage"] == 50


async def test_4_ai_quiz_generator_answer_protection_and_grading(
    async_client: httpx.AsyncClient, monkeypatch
):
    monkeypatch.setattr("app.services.ai_service.get_ai_provider", lambda: MockAIProvider("quiz"))
    session = await _register(async_client, "Quiz User", "quiz@example.com")

    gen = await async_client.post(
        "/api/v1/ai/quiz/generate",
        headers={"X-CSRF-Token": session["csrf"]},
        json={
            "skill_name": "Photography",
            "topic": "Lighting & Exposure",
            "difficulty": "Beginner",
            "num_questions": 2,
        },
    )
    assert gen.status_code == 201
    quiz = gen.json()["data"]
    q1 = quiz["questions"][0]
    q2 = quiz["questions"][1]

    # Correct answers and explanations must NOT be exposed before submission
    assert "correct_answers" not in q1
    assert "explanation" not in q1

    sub = await async_client.post(
        f"/api/v1/ai/quiz/{quiz['quiz_id']}/submit",
        headers={"X-CSRF-Token": session["csrf"]},
        json={"answers": {q1["question_id"]: "Shutter speed", q2["question_id"]: "True"}},
    )
    assert sub.status_code == 200
    res_data = sub.json()["data"]
    assert res_data["score_percent"] == 100
    assert res_data["passed"] is True
    assert q1["question_id"] in res_data["explanations"]

    attempts = await async_client.get("/api/v1/ai/quiz/attempts")
    assert attempts.status_code == 200
    assert len(attempts.json()["data"]) == 1
