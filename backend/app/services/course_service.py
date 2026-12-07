from uuid import UUID
import math
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.models.course import (
    _count_lessons,
    build_course_document,
    serialize_course,
    serialize_enrollment,
    slugify_title,
)
from app.schemas.course import (
    AssignmentCreateRequest,
    AssignmentSubmitRequest,
    CourseCreateRequest,
    CourseSubmitRequest,
    CourseUpdateRequest,
    QuizCreateRequest,
    QuizSubmitRequest,
    ReviewCreateRequest,
)
from app.services.database_service import DatabaseService
from app.services.learning_activity_service import record_learning_activity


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


def _is_instructor_or_admin(course_doc: Dict[str, Any], user: Optional[Dict[str, Any]]) -> bool:
    if not user:
        return False
    return str(course_doc.get("instructor_id")) == user["id"] or user.get("role") == "admin"


async def _course_metrics(course_id: UUID) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    enrollments = await _find_all(db.enrollments, {"course_id": course_id}, limit=2000)
    reviews = await _find_all(db.reviews, {"course_id": course_id}, limit=1000)
    avg_rating = (
        round(sum(r["rating"] for r in reviews) / len(reviews), 1)
        if reviews
        else None
    )
    return {
        "enrollment_count": len(enrollments),
        "average_rating": avg_rating,
        "review_count": len(reviews),
    }


async def _user_course_flags(user_id: Optional[str]) -> Dict[str, Set[str]]:
    if not user_id or not is_valid_uuid(user_id):
        return {"saved": set(), "enrolled": set()}
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user_id)
    saved = await _find_all(db.saved_courses, {"user_id": u_oid}, limit=500)
    enrolled = await _find_all(db.enrollments, {"user_id": u_oid}, limit=500)
    return {
        "saved": {str(d["course_id"]) for d in saved},
        "enrolled": {str(d["course_id"]) for d in enrolled},
    }


async def verify_course_creator_eligibility(
    user: Dict[str, Any],
    skill_doc: Optional[Dict[str, Any]] = None,
    certificate_verification_code: Optional[str] = None,
) -> Dict[str, Any]:
    """Verify whether a user is genuine and holds a valid certificate for course creation."""
    if user.get("account_status", "active") != "active":
        raise AppException(
            message="Suspended or inactive accounts cannot create courses.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ACCOUNT_NOT_ACTIVE",
        )

    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    user_certs = await db.certificates.find({"user_id": u_oid, "status": "issued"}).to_list(length=200)

    # Explicit certificate verification code check (strictly validated against DB & owner)
    code_clean = (certificate_verification_code or "").strip()
    if code_clean:
        matched_by_code = next(
            (
                c
                for c in user_certs
                if c.get("verification_code") == code_clean or c.get("certificate_id") == code_clean
            ),
            None,
        )
        if not matched_by_code:
            raise AppException(
                message="Invalid, revoked, or unowned certificate verification code.",
                status_code=status.HTTP_403_FORBIDDEN,
                error_code="INVALID_CERTIFICATE_CODE",
            )
        return {
            "is_genuine": True,
            "creator_verified": True,
            "verification_method": "certificate_code",
            "verified_certificate_id": matched_by_code.get("certificate_id"),
            "certificates_count": len(user_certs),
            "requires_certificate": get_settings().REQUIRE_CERTIFICATE_FOR_COURSE_CREATION,
        }

    # Automatic match against user's issued certificates for the target skill
    skill_name_lower = (skill_doc.get("name", "") if skill_doc else "").strip().lower()
    skill_id_str = str(skill_doc["_id"]) if skill_doc else ""
    matched_cert = next(
        (
            c
            for c in user_certs
            if (skill_id_str and str(c.get("skill_id", "")) == skill_id_str)
            or (skill_name_lower and skill_name_lower in (c.get("title", "") + " " + c.get("skill_name", "")).lower())
        ),
        None,
    )
    if matched_cert:
        return {
            "is_genuine": True,
            "creator_verified": True,
            "verification_method": "certificate",
            "verified_certificate_id": matched_cert.get("certificate_id"),
            "certificates_count": len(user_certs),
            "requires_certificate": get_settings().REQUIRE_CERTIFICATE_FOR_COURSE_CREATION,
        }

    if user.get("role") in ("admin", "super_admin"):
        return {
            "is_genuine": True,
            "creator_verified": True,
            "verification_method": "admin",
            "verified_certificate_id": None,
            "certificates_count": len(user_certs),
            "requires_certificate": get_settings().REQUIRE_CERTIFICATE_FOR_COURSE_CREATION,
        }

    if get_settings().REQUIRE_CERTIFICATE_FOR_COURSE_CREATION:
        raise AppException(
            message="A verified skill/course certificate is required before creating a course.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="CERTIFICATE_VERIFICATION_REQUIRED",
        )

    return {
        "is_genuine": bool(user.get("email_verified") or user.get("onboarding_completed")),
        "creator_verified": False,
        "verification_method": "unverified",
        "verified_certificate_id": None,
        "certificates_count": len(user_certs),
        "requires_certificate": False,
    }


async def create_course(payload: CourseCreateRequest, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    skill_oid = _oid(payload.skill_id, "skill ID")
    skill_doc = await db.skills.find_one({"_id": skill_oid})
    if not skill_doc:
        raise AppException(
            message="Associated skill not found in catalog.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="SKILL_NOT_FOUND",
        )

    verification = await verify_course_creator_eligibility(
        user=user,
        skill_doc=skill_doc,
        certificate_verification_code=payload.certificate_verification_code,
    )

    base_slug = slugify_title(payload.title)
    slug = base_slug
    counter = 1
    while await db.courses.find_one({"slug": slug}):
        counter += 1
        slug = f"{base_slug}-{counter}"

    sections_raw = [sec.model_dump() for sec in payload.sections]
    course_doc = build_course_document(
        instructor_id=user["id"],
        instructor_name=user.get("full_name", "Instructor"),
        title=payload.title,
        slug=slug,
        short_description=payload.short_description,
        full_description=payload.full_description,
        skill_id=str(skill_oid),
        skill_name=skill_doc.get("name", ""),
        category=payload.category,
        subcategory=payload.subcategory,
        thumbnail_url=payload.thumbnail_url,
        difficulty=payload.difficulty,
        language=payload.language,
        prerequisites=payload.prerequisites,
        learning_outcomes=payload.learning_outcomes,
        target_level=payload.target_level,
        estimated_duration=payload.estimated_duration,
        price=payload.price,
        currency=payload.currency,
        is_free=payload.is_free,
        sections=sections_raw,
        status="draft",
        visibility=payload.visibility,
        creator_verified=verification["creator_verified"],
        verification_method=verification["verification_method"],
        verified_certificate_id=verification["verified_certificate_id"],
    )
    res = await db.courses.insert_one(course_doc)
    course_doc["_id"] = res.inserted_id
    return serialize_course(course_doc)


async def list_courses(
    q: str = "",
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    is_free: Optional[bool] = None,
    skill_id: Optional[str] = None,
    sort: str = "newest",
    page: int = 1,
    limit: int = 12,
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    all_docs = await _find_all(db.courses, {"status": "published", "visibility": "public"}, limit=500)

    filtered: List[Dict[str, Any]] = []
    q_lower = q.strip().lower()
    for doc in all_docs:
        if category and doc.get("category", "").lower() != category.strip().lower():
            continue
        if difficulty and doc.get("difficulty", "").lower() != difficulty.strip().lower():
            continue
        if is_free is not None and bool(doc.get("is_free", True)) != is_free:
            continue
        if skill_id and str(doc.get("skill_id")) != skill_id:
            continue
        if q_lower:
            hay = " ".join(
                [
                    doc.get("title", ""),
                    doc.get("short_description", ""),
                    doc.get("skill_name", ""),
                    doc.get("category", ""),
                    doc.get("instructor_name", ""),
                ]
            ).lower()
            if q_lower not in hay:
                continue
        filtered.append(doc)

    flags = await _user_course_flags(user_id)
    enriched: List[Dict[str, Any]] = []
    for doc in filtered:
        metrics = await _course_metrics(doc["_id"])
        cid = str(doc["_id"])
        enriched.append(
            serialize_course(
                doc,
                enrollment_count=metrics["enrollment_count"],
                average_rating=metrics["average_rating"],
                review_count=metrics["review_count"],
                is_saved=cid in flags["saved"],
                is_enrolled=cid in flags["enrolled"],
            )
        )

    if sort == "popular":
        enriched.sort(key=lambda c: c["enrollment_count"], reverse=True)
    elif sort == "rating":
        enriched.sort(key=lambda c: c["average_rating"] or 0.0, reverse=True)
    else:
        enriched.sort(
            key=lambda c: c["created_at"].timestamp() if c.get("created_at") else 0.0,
            reverse=True,
        )

    total = len(enriched)
    safe_limit = max(1, min(50, limit))
    total_pages = max(1, math.ceil(total / safe_limit)) if total > 0 else 1
    safe_page = max(1, min(page, total_pages))
    start = (safe_page - 1) * safe_limit
    return {
        "items": enriched[start : start + safe_limit],
        "total": total,
        "page": safe_page,
        "limit": safe_limit,
        "total_pages": total_pages,
    }


async def get_course_detail(course_id: str, user: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    doc = await db.courses.find_one({"_id": c_oid})
    if not doc:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )

    if doc.get("status") != "published" and not _is_instructor_or_admin(doc, user):
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )

    metrics = await _course_metrics(c_oid)
    flags = await _user_course_flags(user["id"] if user else None)
    return serialize_course(
        doc,
        enrollment_count=metrics["enrollment_count"],
        average_rating=metrics["average_rating"],
        review_count=metrics["review_count"],
        is_saved=str(c_oid) in flags["saved"],
        is_enrolled=str(c_oid) in flags["enrolled"],
    )


async def update_course(
    course_id: str,
    payload: CourseUpdateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    doc = await db.courses.find_one({"_id": c_oid})
    if not doc:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )
    if not _is_instructor_or_admin(doc, user):
        raise AppException(
            message="You do not have permission to modify this course.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    updates = payload.model_dump(exclude_unset=True)
    if "skill_id" in updates:
        s_oid = _oid(updates["skill_id"], "skill ID")
        skill_doc = await db.skills.find_one({"_id": s_oid})
        if not skill_doc:
            raise AppException(
                message="Associated skill not found.",
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="SKILL_NOT_FOUND",
            )
        updates["skill_id"] = s_oid
        updates["skill_name"] = skill_doc.get("name", "")
    updates["updated_at"] = datetime.now(timezone.utc)
    if updates.get("status") == "published" and not doc.get("published_at"):
        updates["published_at"] = updates["updated_at"]

    await db.courses.update_one({"_id": c_oid}, {"$set": updates})
    updated = await db.courses.find_one({"_id": c_oid})
    metrics = await _course_metrics(c_oid)
    return serialize_course(updated, **metrics)


async def delete_course(course_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    doc = await db.courses.find_one({"_id": c_oid})
    if not doc:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )
    if not _is_instructor_or_admin(doc, user):
        raise AppException(
            message="You do not have permission to delete this course.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )
    await db.courses.delete_many({"_id": c_oid})


async def submit_or_publish_course(
    course_id: str,
    payload: CourseSubmitRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    doc = await db.courses.find_one({"_id": c_oid})
    if not doc:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )
    if not _is_instructor_or_admin(doc, user):
        raise AppException(
            message="You do not have permission to publish this course.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    now = datetime.now(timezone.utc)
    next_status = "published" if payload.action == "publish" else "pending_review"
    updates: Dict[str, Any] = {"status": next_status, "updated_at": now}
    if next_status == "published":
        updates["published_at"] = now

    await db.courses.update_one({"_id": c_oid}, {"$set": updates})
    updated = await db.courses.find_one({"_id": c_oid})
    metrics = await _course_metrics(c_oid)
    return serialize_course(updated, **metrics)


async def enroll_in_course(course_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )
    if course.get("status") != "published":
        raise AppException(
            message="Cannot enroll in an unpublished or archived course.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="COURSE_NOT_PUBLISHED",
        )

    u_oid = parse_uuid(user["id"])
    existing = await db.enrollments.find_one({"user_id": u_oid, "course_id": c_oid})
    if existing:
        raise AppException(
            message="You are already enrolled in this course.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="ALREADY_ENROLLED",
        )

    now = datetime.now(timezone.utc)
    total_lessons = _count_lessons(course.get("sections", []))
    doc = {
        "user_id": u_oid,
        "course_id": c_oid,
        "enrolled_at": now,
        "status": "active",
        "completed_lessons": [],
        "total_lessons": total_lessons,
        "progress_percentage": 0,
        "last_accessed_at": now,
        "completed_at": None,
    }
    res = await db.enrollments.insert_one(doc)
    doc["_id"] = res.inserted_id
    await record_learning_activity(
        user_id=user["id"],
        activity_type="course_enrolled",
        entity_type="course",
        entity_id=str(c_oid),
        skill_id=str(course["skill_id"]) if course.get("skill_id") else None,
        duration_minutes=0,
        deduplicate=True,
    )
    return serialize_enrollment(doc, course=course)


async def get_user_enrollments(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.enrollments, {"user_id": parse_uuid(user["id"])}, limit=200)
    results: List[Dict[str, Any]] = []
    for doc in docs:
        course = await db.courses.find_one({"_id": doc["course_id"]})
        results.append(serialize_enrollment(doc, course=course))
    return results


async def get_enrollment_by_id(enrollment_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    e_oid = _oid(enrollment_id, "enrollment ID")
    doc = await db.enrollments.find_one({"_id": e_oid})
    if not doc:
        raise AppException(
            message="Enrollment not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="ENROLLMENT_NOT_FOUND",
        )
    if str(doc["user_id"]) != user["id"]:
        raise AppException(
            message="You do not have access to this enrollment.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )
    course = await db.courses.find_one({"_id": doc["course_id"]})
    return serialize_enrollment(doc, course=course)


async def get_course_curriculum(course_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )

    is_owner = _is_instructor_or_admin(course, user)
    enrollment = await db.enrollments.find_one(
        {"user_id": parse_uuid(user["id"]), "course_id": c_oid}
    )
    if not is_owner and not enrollment:
        raise AppException(
            message="Enroll in this course to access lesson content.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ENROLLMENT_REQUIRED",
        )

    return {
        "course_id": str(course["_id"]),
        "title": course.get("title", ""),
        "sections": course.get("sections", []),
    }


async def mark_lesson_complete(
    lesson_id: str,
    course_id: str,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )

    u_oid = parse_uuid(user["id"])
    enrollment = await db.enrollments.find_one({"user_id": u_oid, "course_id": c_oid})
    if not enrollment:
        raise AppException(
            message="You must be enrolled in this course to track lesson progress.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ENROLLMENT_REQUIRED",
        )

    all_lesson_ids = [
        lesson["lesson_id"]
        for sec in course.get("sections", [])
        for lesson in sec.get("lessons", [])
    ]
    if lesson_id not in all_lesson_ids:
        raise AppException(
            message="Lesson not found in this course.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="LESSON_NOT_FOUND",
        )

    completed = list(enrollment.get("completed_lessons", []))
    newly_completed = lesson_id not in completed
    if newly_completed:
        completed.append(lesson_id)

    total_lessons = len(all_lesson_ids)
    progress = round((len(completed) / total_lessons) * 100) if total_lessons > 0 else 0
    now = datetime.now(timezone.utc)
    next_status = "completed" if progress == 100 else "active"
    completed_at = now if progress == 100 else enrollment.get("completed_at")

    await db.enrollments.update_one(
        {"_id": enrollment["_id"]},
        {
            "$set": {
                "completed_lessons": completed,
                "total_lessons": total_lessons,
                "progress_percentage": progress,
                "status": next_status,
                "last_accessed_at": now,
                "completed_at": completed_at,
            }
        },
    )
    updated = await db.enrollments.find_one({"_id": enrollment["_id"]})
    if newly_completed:
        await record_learning_activity(
            user_id=user["id"],
            activity_type="lesson_completed",
            entity_type="lesson",
            entity_id=f"{c_oid}:{lesson_id}",
            skill_id=str(course["skill_id"]) if course.get("skill_id") else None,
            duration_minutes=15,
            deduplicate=True,
        )
    return serialize_enrollment(updated, course=course)


async def create_quiz(
    course_id: str,
    payload: QuizCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )
    if not _is_instructor_or_admin(course, user):
        raise AppException(
            message="Only the course instructor can create quizzes.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    doc = {
        "course_id": c_oid,
        "title": payload.title,
        "instructions": payload.instructions,
        "pass_score": payload.pass_score,
        "questions": [q.model_dump() for q in payload.questions],
        "created_at": datetime.now(timezone.utc),
    }
    res = await db.quizzes.insert_one(doc)
    return {
        "quiz_id": str(res.inserted_id),
        "course_id": str(c_oid),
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
            for q in doc["questions"]
        ],
    }


async def get_course_quizzes(course_id: str, user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )

    is_owner = _is_instructor_or_admin(course, user)
    enrolled = await db.enrollments.find_one({"user_id": parse_uuid(user["id"]), "course_id": c_oid})
    if not is_owner and not enrolled:
        raise AppException(
            message="Enroll in this course to access quizzes.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ENROLLMENT_REQUIRED",
        )

    docs = await _find_all(db.quizzes, {"course_id": c_oid}, limit=50)
    # Strip correct_answers and explanations so answers are never exposed before submission
    return [
        {
            "quiz_id": str(d["_id"]),
            "course_id": str(d["course_id"]),
            "title": d["title"],
            "instructions": d.get("instructions", ""),
            "pass_score": d.get("pass_score", 70),
            "questions": [
                {
                    "question_id": q["question_id"],
                    "question_type": q["question_type"],
                    "prompt": q["prompt"],
                    "options": q.get("options", []),
                }
                for q in d.get("questions", [])
            ],
        }
        for d in docs
    ]


async def submit_quiz(
    quiz_id: str,
    payload: QuizSubmitRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    q_oid = _oid(quiz_id, "quiz ID")
    quiz = await db.quizzes.find_one({"_id": q_oid})
    if not quiz:
        raise AppException(
            message="Quiz not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="QUIZ_NOT_FOUND",
        )

    enrolled = await db.enrollments.find_one(
        {"user_id": parse_uuid(user["id"]), "course_id": quiz["course_id"]}
    )
    if not enrolled:
        raise AppException(
            message="Enroll in the course to submit quizzes.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ENROLLMENT_REQUIRED",
        )

    questions = quiz.get("questions", [])
    correct_count = 0
    explanations: Dict[str, str] = {}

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
        if q.get("explanation"):
            explanations[qid] = q["explanation"]

    total_q = len(questions)
    score_percent = round((correct_count / total_q) * 100) if total_q > 0 else 0
    passed = score_percent >= quiz.get("pass_score", 70)
    now = datetime.now(timezone.utc)

    attempt_doc = {
        "quiz_id": q_oid,
        "course_id": quiz["course_id"],
        "user_id": parse_uuid(user["id"]),
        "score_percent": score_percent,
        "passed": passed,
        "correct_count": correct_count,
        "total_questions": total_q,
        "submitted_at": now,
    }
    res = await db.quiz_attempts.insert_one(attempt_doc)
    await record_learning_activity(
        user_id=user["id"],
        activity_type="quiz_submitted",
        entity_type="quiz",
        entity_id=str(q_oid),
        duration_minutes=10,
        metadata={"score_percent": score_percent, "passed": passed},
    )
    return {
        "attempt_id": str(res.inserted_id),
        "quiz_id": str(q_oid),
        "score_percent": score_percent,
        "passed": passed,
        "correct_count": correct_count,
        "total_questions": total_q,
        "explanations": explanations,
        "submitted_at": now,
    }


async def create_assignment(
    payload: AssignmentCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(payload.course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )
    if not _is_instructor_or_admin(course, user):
        raise AppException(
            message="Only the course instructor can create assignments.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="FORBIDDEN",
        )

    doc = {
        "course_id": c_oid,
        "title": payload.title,
        "instructions": payload.instructions,
        "due_date": payload.due_date,
        "accepted_file_types": [ext.lower() for ext in payload.accepted_file_types],
        "max_file_size_mb": payload.max_file_size_mb,
        "allow_resubmission": payload.allow_resubmission,
        "created_at": datetime.now(timezone.utc),
    }
    res = await db.assignments.insert_one(doc)
    return {
        "assignment_id": str(res.inserted_id),
        "course_id": str(c_oid),
        "title": doc["title"],
        "instructions": doc["instructions"],
        "due_date": doc["due_date"],
        "accepted_file_types": doc["accepted_file_types"],
        "max_file_size_mb": doc["max_file_size_mb"],
        "allow_resubmission": doc["allow_resubmission"],
        "submission": None,
    }


async def list_assignments(
    course_id: Optional[str],
    user: Dict[str, Any],
) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])

    if course_id:
        c_oid = _oid(course_id, "course ID")
        course = await db.courses.find_one({"_id": c_oid})
        if not course:
            raise AppException(
                message="Course not found.",
                status_code=status.HTTP_404_NOT_FOUND,
                error_code="COURSE_NOT_FOUND",
            )
        is_owner = _is_instructor_or_admin(course, user)
        enrolled = await db.enrollments.find_one({"user_id": u_oid, "course_id": c_oid})
        if not is_owner and not enrolled:
            raise AppException(
                message="Enroll in this course to view assignments.",
                status_code=status.HTTP_403_FORBIDDEN,
                error_code="ENROLLMENT_REQUIRED",
            )
        docs = await _find_all(db.assignments, {"course_id": c_oid}, limit=50)
    else:
        enrollments = await _find_all(db.enrollments, {"user_id": u_oid}, limit=100)
        enrolled_cids = {e["course_id"] for e in enrollments}
        all_assignments = await _find_all(db.assignments, {}, limit=200)
        docs = [a for a in all_assignments if a["course_id"] in enrolled_cids]

    results: List[Dict[str, Any]] = []
    for d in docs:
        sub = await db.assignment_submissions.find_one(
            {"assignment_id": d["_id"], "user_id": u_oid}
        )
        results.append(
            {
                "assignment_id": str(d["_id"]),
                "course_id": str(d["course_id"]),
                "title": d["title"],
                "instructions": d["instructions"],
                "due_date": d.get("due_date"),
                "accepted_file_types": d.get("accepted_file_types", []),
                "max_file_size_mb": d.get("max_file_size_mb", 10),
                "allow_resubmission": d.get("allow_resubmission", True),
                "submission": {
                    "status": sub.get("status", "submitted"),
                    "text_response": sub.get("text_response", ""),
                    "file_name": sub.get("file_name"),
                    "submitted_at": sub.get("submitted_at"),
                    "feedback": sub.get("feedback"),
                }
                if sub
                else None,
            }
        )
    return results


async def submit_assignment(
    assignment_id: str,
    payload: AssignmentSubmitRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    a_oid = _oid(assignment_id, "assignment ID")
    assignment = await db.assignments.find_one({"_id": a_oid})
    if not assignment:
        raise AppException(
            message="Assignment not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="ASSIGNMENT_NOT_FOUND",
        )

    u_oid = parse_uuid(user["id"])
    enrolled = await db.enrollments.find_one(
        {"user_id": u_oid, "course_id": assignment["course_id"]}
    )
    if not enrolled:
        raise AppException(
            message="Enroll in the course to submit assignments.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ENROLLMENT_REQUIRED",
        )

    if not payload.text_response.strip() and not payload.file_name:
        raise AppException(
            message="Provide a text response or attach a file.",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="EMPTY_SUBMISSION",
        )

    if payload.file_name:
        ext = "." + payload.file_name.rsplit(".", 1)[-1].lower() if "." in payload.file_name else ""
        allowed = [t.lower() for t in assignment.get("accepted_file_types", [])]
        if allowed and ext not in allowed:
            raise AppException(
                message=f"File type '{ext}' is not accepted. Allowed: {', '.join(allowed)}",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                error_code="INVALID_FILE_TYPE",
            )
        max_bytes = assignment.get("max_file_size_mb", 10) * 1024 * 1024
        if payload.file_size_bytes is not None and payload.file_size_bytes > max_bytes:
            raise AppException(
                message=f"File exceeds maximum size of {assignment.get('max_file_size_mb', 10)} MB.",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                error_code="FILE_TOO_LARGE",
            )

    existing = await db.assignment_submissions.find_one({"assignment_id": a_oid, "user_id": u_oid})
    if existing and not assignment.get("allow_resubmission", True):
        raise AppException(
            message="Resubmission is not permitted for this assignment.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="RESUBMISSION_NOT_ALLOWED",
        )

    now = datetime.now(timezone.utc)
    await db.assignment_submissions.update_one(
        {"assignment_id": a_oid, "user_id": u_oid},
        {
            "$set": {
                "assignment_id": a_oid,
                "course_id": assignment["course_id"],
                "user_id": u_oid,
                "text_response": payload.text_response.strip(),
                "file_name": payload.file_name,
                "file_size_bytes": payload.file_size_bytes,
                "file_url": payload.file_url,
                "status": "submitted",
                "submitted_at": now,
            }
        },
        upsert=True,
    )
    return {
        "assignment_id": str(a_oid),
        "status": "submitted",
        "text_response": payload.text_response.strip(),
        "file_name": payload.file_name,
        "submitted_at": now,
    }


async def list_course_reviews(course_id: str) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    docs = await _find_all(db.reviews, {"course_id": c_oid}, limit=200)
    return [
        {
            "review_id": str(d["_id"]),
            "course_id": str(d["course_id"]),
            "user_id": str(d["user_id"]),
            "reviewer_name": d.get("reviewer_name", "Student"),
            "rating": d["rating"],
            "comment": d["comment"],
            "instructor_response": d.get("instructor_response"),
            "created_at": d["created_at"],
        }
        for d in docs
    ]


async def create_course_review(
    course_id: str,
    payload: ReviewCreateRequest,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )

    u_oid = parse_uuid(user["id"])
    enrolled = await db.enrollments.find_one({"user_id": u_oid, "course_id": c_oid})
    if not enrolled:
        raise AppException(
            message="Only enrolled students can review this course.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ENROLLMENT_REQUIRED",
        )

    existing = await db.reviews.find_one({"user_id": u_oid, "course_id": c_oid})
    if existing:
        raise AppException(
            message="You have already reviewed this course.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="DUPLICATE_REVIEW",
        )

    now = datetime.now(timezone.utc)
    doc = {
        "course_id": c_oid,
        "user_id": u_oid,
        "reviewer_name": user.get("full_name", "Student"),
        "rating": payload.rating,
        "comment": payload.comment,
        "instructor_response": None,
        "created_at": now,
    }
    res = await db.reviews.insert_one(doc)
    doc["_id"] = res.inserted_id
    return {
        "review_id": str(doc["_id"]),
        "course_id": str(c_oid),
        "user_id": str(u_oid),
        "reviewer_name": doc["reviewer_name"],
        "rating": doc["rating"],
        "comment": doc["comment"],
        "instructor_response": None,
        "created_at": now,
    }


async def save_course_for_user(course_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    course = await db.courses.find_one({"_id": c_oid})
    if not course:
        raise AppException(
            message="Course not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="COURSE_NOT_FOUND",
        )
    u_oid = parse_uuid(user["id"])
    await db.saved_courses.update_one(
        {"user_id": u_oid, "course_id": c_oid},
        {"$setOnInsert": {"user_id": u_oid, "course_id": c_oid, "saved_at": datetime.now(timezone.utc)}},
        upsert=True,
    )


async def unsave_course_for_user(course_id: str, user: Dict[str, Any]) -> None:
    db = DatabaseService.get_db()
    c_oid = _oid(course_id, "course ID")
    await db.saved_courses.delete_many({"user_id": parse_uuid(user["id"]), "course_id": c_oid})


async def get_instructor_overview(user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    u_oid = parse_uuid(user["id"])
    my_courses = await _find_all(db.courses, {"instructor_id": u_oid}, limit=200)

    serialized_courses: List[Dict[str, Any]] = []
    all_enrollments: List[Dict[str, Any]] = []

    for course in my_courses:
        metrics = await _course_metrics(course["_id"])
        serialized_courses.append(serialize_course(course, **metrics))
        enrolls = await _find_all(db.enrollments, {"course_id": course["_id"]}, limit=200)
        for e in enrolls:
            all_enrollments.append(serialize_enrollment(e, course=course))

    total_courses = len(my_courses)
    published_courses = sum(1 for c in my_courses if c.get("status") == "published")
    draft_courses = sum(1 for c in my_courses if c.get("status") == "draft")
    total_enrollments = len(all_enrollments)
    avg_completion = (
        round(sum(e["progress_percentage"] for e in all_enrollments) / total_enrollments)
        if total_enrollments > 0
        else 0
    )

    return {
        "total_courses": total_courses,
        "published_courses": published_courses,
        "draft_courses": draft_courses,
        "total_enrollments": total_enrollments,
        "average_completion_rate": avg_completion,
        "courses": serialized_courses,
        "recent_enrollments": all_enrollments[:10],
    }
