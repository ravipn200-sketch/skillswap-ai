from uuid import UUID
import json
import math
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.schemas.ai_schemas import (
    AIQuizGenerateRequest,
    AIQuizSubmitRequest,
    ConversationCreateRequest,
    MessageSendRequest,
    RoadmapGenerateRequest,
    RoadmapSaveRequest,
    RoadmapUpdateRequest,
)
from app.services.ai_prompt_templates import (
    build_quiz_prompt,
    build_roadmap_prompt,
    build_tutor_system_prompt,
)
from app.services.ai_provider import get_ai_provider
from app.services.database_service import DatabaseService
from app.services.platform_settings_service import get_ai_platform_settings
from app.services.profile_service import get_or_create_profile


def _oid(raw: str, label: str = "ID") -> UUID:
    if not is_valid_uuid(raw):
        raise AppException(
            message=f"Invalid {label} format.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=f"INVALID_{label.upper().replace(' ', '_')}",
        )
    return parse_uuid(raw)


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 500) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


def _serialize_conversation(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "conversation_id": str(doc["_id"]),
        "user_id": str(doc["user_id"]),
        "title": doc.get("title", "Learning Session"),
        "skill_id": str(doc["skill_id"]) if doc.get("skill_id") else None,
        "learning_context": doc.get("learning_context", ""),
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }


def _serialize_message(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "message_id": str(doc["_id"]),
        "conversation_id": str(doc["conversation_id"]),
        "user_id": str(doc["user_id"]),
        "role": doc["role"],
        "content": doc["content"],
        "model": doc.get("model"),
        "token_usage": doc.get("token_usage"),
        "created_at": doc["created_at"],
    }


def _serialize_roadmap(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "roadmap_id": str(doc["_id"]),
        "user_id": str(doc["user_id"]),
        "skill_id": str(doc["skill_id"]) if doc.get("skill_id") else None,
        "skill_name": doc.get("skill_name", ""),
        "current_level": doc.get("current_level", "Beginner"),
        "target_level": doc.get("target_level", "Intermediate"),
        "estimated_duration": doc.get("estimated_duration", "8 weeks"),
        "weekly_hours": int(doc.get("weekly_hours", 6)),
        "milestones": doc.get("milestones", []),
        "recommended_resources": doc.get("recommended_resources", []),
        "progress_percentage": int(doc.get("progress_percentage", 0)),
        "status": doc.get("status", "active"),
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }


async def _daily_usage_count(user_id: str) -> int:
    db = DatabaseService.get_db()
    since = datetime.now(timezone.utc) - timedelta(hours=24)
    logs = await _find_all(db.ai_usage_logs, {"user_id": parse_uuid(user_id)}, limit=500)
    count = 0
    for log in logs:
        ts = log.get("created_at")
        if isinstance(ts, datetime):
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            if ts >= since:
                count += 1
    return count


async def _check_and_log_usage(user_id: str, action: str, token_usage: Dict[str, int]) -> None:
    db = DatabaseService.get_db()
    await db.ai_usage_logs.insert_one(
        {
            "user_id": parse_uuid(user_id),
            "action": action,
            "token_usage": token_usage,
            "created_at": datetime.now(timezone.utc),
        }
    )


async def _enforce_daily_limit(user_id: str) -> None:
    ai_cfg = await get_ai_platform_settings()
    limit = ai_cfg["ai_daily_message_limit"]
    used = await _daily_usage_count(user_id)
    if used >= limit:
        raise AppException(
            message=f"Daily AI usage limit ({limit} requests/24h) reached.",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            error_code="AI_DAILY_LIMIT_REACHED",
        )


async def get_ai_status(user: Dict[str, Any]) -> Dict[str, Any]:
    settings = get_settings()
    ai_cfg = await get_ai_platform_settings()
    used = await _daily_usage_count(user["id"])
    return {
        "configured": settings.is_ai_configured,
        "provider": ai_cfg["provider"],
        "model": ai_cfg["model"],
        "daily_limit": ai_cfg["ai_daily_message_limit"],
        "daily_used": used,
        "message": (
            "AI Tutor and Roadmap Generator are ready."
            if settings.is_ai_configured
            else "AI provider credentials are not configured. Set AI_API_KEY in backend/.env to enable AI responses."
        ),
    }


async def create_conversation(
    payload: ConversationCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    skill_oid = _oid(payload.skill_id, "skill ID") if payload.skill_id else None
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": parse_uuid(user["id"]),
        "title": payload.title.strip(),
        "skill_id": skill_oid,
        "learning_context": payload.learning_context.strip(),
        "created_at": now,
        "updated_at": now,
    }
    res = await db.ai_conversations.insert_one(doc)
    doc["_id"] = res.inserted_id
    return _serialize_conversation(doc)


async def list_conversations(
    user: Dict[str, Any],
    q: str = "",
    page: int = 1,
    limit: int = 20,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.ai_conversations, {"user_id": parse_uuid(user["id"])}, limit=200)
    q_lower = q.strip().lower()
    if q_lower:
        docs = [d for d in docs if q_lower in d.get("title", "").lower()]
    docs.sort(key=lambda d: d["updated_at"].timestamp(), reverse=True)
    total = len(docs)
    start = (max(1, page) - 1) * limit
    return {
        "items": [_serialize_conversation(d) for d in docs[start : start + limit]],
        "total": total,
        "page": page,
        "limit": limit,
    }


async def rename_conversation(
    conversation_id: str,
    title: str,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(conversation_id, "conversation ID")
    doc = await db.ai_conversations.find_one({"_id": c_oid})
    if not doc:
        raise AppException("Conversation not found.", status.HTTP_404_NOT_FOUND, "CONVERSATION_NOT_FOUND")
    if str(doc["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    now = datetime.now(timezone.utc)
    await db.ai_conversations.update_one(
        {"_id": c_oid},
        {"$set": {"title": title.strip(), "updated_at": now}},
    )
    updated = await db.ai_conversations.find_one({"_id": c_oid})
    return _serialize_conversation(updated)


async def delete_conversation(conversation_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    c_oid = _oid(conversation_id, "conversation ID")
    doc = await db.ai_conversations.find_one({"_id": c_oid})
    if not doc:
        raise AppException("Conversation not found.", status.HTTP_404_NOT_FOUND, "CONVERSATION_NOT_FOUND")
    if str(doc["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    await db.ai_messages.delete_many({"conversation_id": c_oid})
    await db.ai_conversations.delete_many({"_id": c_oid})


async def list_messages(
    conversation_id: str,
    user: Dict[str, Any],
    page: int = 1,
    limit: int = 50,
) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    c_oid = _oid(conversation_id, "conversation ID")
    conv = await db.ai_conversations.find_one({"_id": c_oid})
    if not conv:
        raise AppException("Conversation not found.", status.HTTP_404_NOT_FOUND, "CONVERSATION_NOT_FOUND")
    if str(conv["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    docs = await _find_all(db.ai_messages, {"conversation_id": c_oid}, limit=300)
    docs.sort(key=lambda d: d["created_at"].timestamp())
    start = (max(1, page) - 1) * limit
    return [_serialize_message(d) for d in docs[start : start + limit]]


async def send_tutor_message(
    conversation_id: str,
    payload: MessageSendRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(conversation_id, "conversation ID")
    conv = await db.ai_conversations.find_one({"_id": c_oid})
    if not conv:
        raise AppException("Conversation not found.", status.HTTP_404_NOT_FOUND, "CONVERSATION_NOT_FOUND")
    if str(conv["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    await _enforce_daily_limit(user["id"])
    provider = get_ai_provider()

    history = await _find_all(db.ai_messages, {"conversation_id": c_oid}, limit=100)
    history.sort(key=lambda d: d["created_at"].timestamp())

    # Trim context window to last 10 messages to prevent excessive token usage
    context_msgs = [
        {"role": m["role"], "content": m["content"]}
        for m in history[-10:]
    ]
    system_prompt = build_tutor_system_prompt(
        teaching_style=payload.teaching_style,
        proficiency=payload.proficiency,
        language=payload.language,
        learning_context=conv.get("learning_context", ""),
    )

    llm_messages = [{"role": "system", "content": system_prompt}] + context_msgs
    if not payload.regenerate_last:
        llm_messages.append({"role": "user", "content": payload.content.strip()})

    ai_res = await provider.generate_chat(llm_messages)

    now = datetime.now(timezone.utc)
    user_msg_out = None
    if not payload.regenerate_last:
        user_msg_doc = {
            "conversation_id": c_oid,
            "user_id": parse_uuid(user["id"]),
            "role": "user",
            "content": payload.content.strip(),
            "model": None,
            "token_usage": None,
            "created_at": now,
        }
        u_ins = await db.ai_messages.insert_one(user_msg_doc)
        user_msg_doc["_id"] = u_ins.inserted_id
        user_msg_out = _serialize_message(user_msg_doc)

    assistant_doc = {
        "conversation_id": c_oid,
        "user_id": parse_uuid(user["id"]),
        "role": "assistant",
        "content": ai_res["content"],
        "model": ai_res.get("model"),
        "token_usage": ai_res.get("token_usage"),
        "created_at": datetime.now(timezone.utc),
    }
    a_ins = await db.ai_messages.insert_one(assistant_doc)
    assistant_doc["_id"] = a_ins.inserted_id

    await db.ai_conversations.update_one(
        {"_id": c_oid},
        {"$set": {"updated_at": datetime.now(timezone.utc)}},
    )
    await _check_and_log_usage(user["id"], "tutor_chat", ai_res.get("token_usage") or {})

    return {
        "user_message": user_msg_out,
        "assistant_message": _serialize_message(assistant_doc),
    }


def _extract_json_block(raw_text: str) -> Dict[str, Any]:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    return json.loads(cleaned)


async def generate_roadmap_proposal(
    payload: RoadmapGenerateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    await _enforce_daily_limit(user["id"])
    provider = get_ai_provider()
    profile = await get_or_create_profile(user)
    db = DatabaseService.get_db()

    pub_courses = await _find_all(db.courses, {"status": "published"}, limit=20)
    recommended_resources = [
        {"title": c["title"], "type": "course", "course_id": str(c["_id"])}
        for c in pub_courses
        if payload.skill_name.lower() in c.get("skill_name", "").lower()
        or payload.skill_name.lower() in c.get("title", "").lower()
    ][:3]

    profile_summary = (
        f"Interests: {', '.join(profile.get('interests', []))}. "
        f"Biography: {profile.get('biography', '')[:120]}"
    )
    prompt = build_roadmap_prompt(
        skill_name=payload.skill_name,
        current_level=payload.current_level,
        target_level=payload.target_level,
        weekly_hours=payload.weekly_hours,
        estimated_duration=payload.estimated_duration,
        learning_style=payload.learning_style,
        language=payload.language,
        profile_summary=profile_summary,
    )
    ai_res = await provider.generate_chat(
        [
            {"role": "system", "content": "You output strictly valid JSON learning roadmaps."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=1400,
    )

    try:
        parsed = _extract_json_block(ai_res["content"])
        raw_milestones = parsed.get("milestones", [])
    except Exception as exc:
        raise AppException(
            message="AI returned an invalid roadmap format. Please try generating again.",
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code="AI_INVALID_JSON",
        ) from exc

    milestones = [
        {
            "milestone_id": str(uuid.uuid4()),
            "title": m.get("title", "Milestone"),
            "description": m.get("description", ""),
            "learning_objectives": m.get("learning_objectives", []),
            "prerequisites": m.get("prerequisites", []),
            "estimated_duration": m.get("estimated_duration", "1 week"),
            "recommended_lessons": m.get("recommended_lessons", []),
            "practice_tasks": m.get("practice_tasks", []),
            "project": m.get("project", ""),
            "completion_criteria": m.get("completion_criteria", ""),
            "status": "pending",
        }
        for m in raw_milestones
    ]
    await _check_and_log_usage(user["id"], "roadmap_generate", ai_res.get("token_usage") or {})

    return {
        "skill_name": payload.skill_name,
        "skill_id": payload.skill_id,
        "current_level": payload.current_level,
        "target_level": payload.target_level,
        "estimated_duration": payload.estimated_duration,
        "weekly_hours": payload.weekly_hours,
        "milestones": milestones,
        "recommended_resources": recommended_resources,
    }


def _compute_roadmap_progress(milestones: List[Dict[str, Any]]) -> int:
    if not milestones:
        return 0
    done = sum(1 for m in milestones if m.get("status") == "completed")
    return round((done / len(milestones)) * 100)


async def save_roadmap(payload: RoadmapSaveRequest, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    now = datetime.now(timezone.utc)
    milestones = [m.model_dump() for m in payload.milestones]
    progress = _compute_roadmap_progress(milestones)
    doc = {
        "user_id": parse_uuid(user["id"]),
        "skill_id": _oid(payload.skill_id, "skill ID") if payload.skill_id else None,
        "skill_name": payload.skill_name.strip(),
        "current_level": payload.current_level,
        "target_level": payload.target_level,
        "estimated_duration": payload.estimated_duration,
        "weekly_hours": payload.weekly_hours,
        "milestones": milestones,
        "recommended_resources": payload.recommended_resources,
        "progress_percentage": progress,
        "status": "completed" if progress == 100 else "active",
        "created_at": now,
        "updated_at": now,
    }
    res = await db.learning_roadmaps.insert_one(doc)
    doc["_id"] = res.inserted_id
    return _serialize_roadmap(doc)


async def list_roadmaps(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.learning_roadmaps, {"user_id": parse_uuid(user["id"])}, limit=100)
    docs.sort(key=lambda d: d["updated_at"].timestamp(), reverse=True)
    return [_serialize_roadmap(d) for d in docs]


async def get_roadmap_by_id(roadmap_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    r_oid = _oid(roadmap_id, "roadmap ID")
    doc = await db.learning_roadmaps.find_one({"_id": r_oid})
    if not doc:
        raise AppException("Roadmap not found.", status.HTTP_404_NOT_FOUND, "ROADMAP_NOT_FOUND")
    if str(doc["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
    return _serialize_roadmap(doc)


async def update_roadmap(
    roadmap_id: str,
    payload: RoadmapUpdateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    r_oid = _oid(roadmap_id, "roadmap ID")
    doc = await db.learning_roadmaps.find_one({"_id": r_oid})
    if not doc:
        raise AppException("Roadmap not found.", status.HTTP_404_NOT_FOUND, "ROADMAP_NOT_FOUND")
    if str(doc["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    updates: Dict[str, Any] = {"updated_at": datetime.now(timezone.utc)}
    if payload.milestones is not None:
        milestones = [m.model_dump() for m in payload.milestones]
        progress = _compute_roadmap_progress(milestones)
        updates["milestones"] = milestones
        updates["progress_percentage"] = progress
        updates["status"] = "completed" if progress == 100 else "active"
    if payload.status is not None:
        updates["status"] = payload.status

    await db.learning_roadmaps.update_one({"_id": r_oid}, {"$set": updates})
    updated = await db.learning_roadmaps.find_one({"_id": r_oid})
    return _serialize_roadmap(updated)


async def delete_roadmap(roadmap_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    r_oid = _oid(roadmap_id, "roadmap ID")
    doc = await db.learning_roadmaps.find_one({"_id": r_oid})
    if not doc:
        raise AppException("Roadmap not found.", status.HTTP_404_NOT_FOUND, "ROADMAP_NOT_FOUND")
    if str(doc["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
    await db.learning_roadmaps.delete_many({"_id": r_oid})


async def generate_ai_quiz(
    payload: AIQuizGenerateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    await _enforce_daily_limit(user["id"])
    provider = get_ai_provider()
    db = DatabaseService.get_db()

    prompt = build_quiz_prompt(
        skill_name=payload.skill_name,
        topic=payload.topic,
        difficulty=payload.difficulty,
        num_questions=payload.num_questions,
        question_types=payload.question_types,
        course_context=payload.course_context,
    )
    ai_res = await provider.generate_chat(
        [
            {"role": "system", "content": "You output strictly valid JSON quizzes."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=1400,
    )

    try:
        parsed = _extract_json_block(ai_res["content"])
        raw_questions = parsed.get("questions", [])
    except Exception as exc:
        raise AppException(
            message="AI returned an invalid quiz format. Please try generating again.",
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code="AI_INVALID_JSON",
        ) from exc

    questions_stored = [
        {
            "question_id": str(uuid.uuid4()),
            "question_type": q.get("question_type", "multiple_choice"),
            "prompt": q.get("prompt", ""),
            "options": q.get("options", []),
            "correct_answers": q.get("correct_answers", []),
            "explanation": q.get("explanation", ""),
        }
        for q in raw_questions
    ]

    now = datetime.now(timezone.utc)
    doc = {
        "user_id": parse_uuid(user["id"]),
        "skill_name": payload.skill_name.strip(),
        "topic": payload.topic.strip(),
        "difficulty": payload.difficulty,
        "title": parsed.get("title", f"{payload.skill_name}: {payload.topic} Quiz"),
        "instructions": parsed.get("instructions", "Answer each question and submit to see your score."),
        "pass_score": 70,
        "questions": questions_stored,
        "created_at": now,
    }
    res = await db.ai_quizzes.insert_one(doc)
    await _check_and_log_usage(user["id"], "quiz_generate", ai_res.get("token_usage") or {})

    # Never expose correct_answers or explanation before submission
    return {
        "quiz_id": str(res.inserted_id),
        "skill_name": doc["skill_name"],
        "topic": doc["topic"],
        "difficulty": doc["difficulty"],
        "title": doc["title"],
        "instructions": doc["instructions"],
        "pass_score": doc["pass_score"],
        "questions": [
            {
                "question_id": q["question_id"],
                "question_type": q["question_type"],
                "prompt": q["prompt"],
                "options": q["options"],
            }
            for q in questions_stored
        ],
        "created_at": now,
    }


async def submit_ai_quiz(
    quiz_id: str,
    payload: AIQuizSubmitRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    q_oid = _oid(quiz_id, "quiz ID")
    quiz = await db.ai_quizzes.find_one({"_id": q_oid})
    if not quiz:
        raise AppException("Quiz not found.", status.HTTP_404_NOT_FOUND, "QUIZ_NOT_FOUND")
    if str(quiz["user_id"]) != user["id"]:
        raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

    questions = quiz.get("questions", [])
    correct_count = 0
    explanations: Dict[str, str] = {}
    correct_answers_map: Dict[str, List[str]] = {}

    for q in questions:
        qid = q["question_id"]
        expected = {str(a).strip().lower() for a in q.get("correct_answers", [])}
        raw_ans = payload.answers.get(qid)
        if isinstance(raw_ans, list):
            given = {str(a).strip().lower() for a in raw_ans}
        elif raw_ans is not None:
            given = {str(raw_ans).strip().lower()}
        else:
            given = set()

        if expected and given == expected:
            correct_count += 1
        explanations[qid] = q.get("explanation", "")
        correct_answers_map[qid] = q.get("correct_answers", [])

    total_q = len(questions)
    score_percent = round((correct_count / total_q) * 100) if total_q > 0 else 0
    passed = score_percent >= quiz.get("pass_score", 70)
    now = datetime.now(timezone.utc)

    attempt = {
        "quiz_id": q_oid,
        "user_id": parse_uuid(user["id"]),
        "skill_name": quiz.get("skill_name", ""),
        "topic": quiz.get("topic", ""),
        "score_percent": score_percent,
        "passed": passed,
        "correct_count": correct_count,
        "total_questions": total_q,
        "submitted_at": now,
    }
    res = await db.ai_quiz_attempts.insert_one(attempt)
    return {
        "attempt_id": str(res.inserted_id),
        "quiz_id": str(q_oid),
        "topic": quiz.get("topic", ""),
        "score_percent": score_percent,
        "passed": passed,
        "correct_count": correct_count,
        "total_questions": total_q,
        "explanations": explanations,
        "correct_answers": correct_answers_map,
        "submitted_at": now,
    }


async def list_ai_quiz_attempts(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.ai_quiz_attempts, {"user_id": parse_uuid(user["id"])}, limit=100)
    docs.sort(key=lambda d: d["submitted_at"].timestamp(), reverse=True)
    return [
        {
            "attempt_id": str(d["_id"]),
            "quiz_id": str(d["quiz_id"]),
            "skill_name": d.get("skill_name", ""),
            "topic": d.get("topic", ""),
            "score_percent": d["score_percent"],
            "passed": d["passed"],
            "correct_count": d["correct_count"],
            "total_questions": d["total_questions"],
            "submitted_at": d["submitted_at"],
        }
        for d in docs
    ]
