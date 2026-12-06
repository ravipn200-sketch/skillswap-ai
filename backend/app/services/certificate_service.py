import secrets
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.db.id_utils import is_valid_uuid, new_uuid, parse_uuid
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.schemas.progress_schemas import CertificateIssueRequest
from app.services.certificate_pdf_service import generate_certificate_pdf_bytes
from app.services.database_service import DatabaseService
from app.services.notification_service import create_notification


async def _find_all(col: Any, query: Dict[str, Any], limit: int = 500) -> List[Dict[str, Any]]:
    cursor = col.find(query)
    if hasattr(cursor, "to_list"):
        return await cursor.to_list(length=limit)
    return list(cursor)[:limit]


def _serialize_certificate(doc: Dict[str, Any]) -> Dict[str, Any]:
    issued_at = doc.get("issued_at")
    completion_date = doc.get("completion_date")
    revoked_at = doc.get("revoked_at")
    created_at = doc.get("created_at")
    return {
        "id": str(doc.get("_id", "")),
        "certificate_id": doc.get("certificate_id", ""),
        "verification_code": doc.get("verification_code", ""),
        "user_id": str(doc.get("user_id", "")),
        "recipient_name_snapshot": doc.get("recipient_name_snapshot", ""),
        "certificate_type": doc.get("certificate_type", ""),
        "entity_id": str(doc.get("entity_id", "")),
        "entity_title_snapshot": doc.get("entity_title_snapshot", ""),
        "completion_date": completion_date.isoformat() if hasattr(completion_date, "isoformat") else completion_date,
        "issued_at": issued_at.isoformat() if hasattr(issued_at, "isoformat") else issued_at,
        "issuer_name": doc.get("issuer_name", "SkillSwap AI"),
        "status": doc.get("status", "issued"),
        "revoked_at": revoked_at.isoformat() if hasattr(revoked_at, "isoformat") else revoked_at,
        "revocation_reason": doc.get("revocation_reason"),
        "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else created_at,
    }


async def _log_certificate_audit(
    certificate_id: str,
    action: str,
    actor_id: str,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    db = DatabaseService.get_db()
    await db.certificate_audit_logs.insert_one(
        {
            "certificate_id": certificate_id,
            "action": action,
            "actor_id": actor_id,
            "details": details or {},
            "created_at": datetime.now(timezone.utc),
        }
    )


async def _verify_eligibility(
    user: Dict[str, Any],
    certificate_type: str,
    entity_id: str,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])

    if not is_valid_uuid(entity_id):
        raise AppException(
            message="Invalid entity ID format.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="INVALID_ENTITY_ID",
        )
    e_oid = parse_uuid(entity_id)

    if certificate_type == "course_completion":
        course = await db.courses.find_one({"_id": e_oid})
        if not course:
            raise AppException("Course not found.", status.HTTP_404_NOT_FOUND, "COURSE_NOT_FOUND")
        if course.get("status") != "published" and not course.get("is_published"):
            raise AppException(
                "Course must be published to issue a certificate.",
                status.HTTP_400_BAD_REQUEST,
                "COURSE_NOT_ELIGIBLE",
            )
        if course.get("certificate_eligible") is False:
            raise AppException(
                "This course is not configured for certificate issuance.",
                status.HTTP_400_BAD_REQUEST,
                "COURSE_NOT_ELIGIBLE",
            )

        enrollment = await db.enrollments.find_one({"user_id": user_oid, "course_id": e_oid})
        if not enrollment:
            raise AppException(
                "You must be enrolled in this course to earn a certificate.",
                status.HTTP_403_FORBIDDEN,
                "ENROLLMENT_REQUIRED",
            )

        total_lessons = int(enrollment.get("total_lessons", 0)) or sum(
            len(s.get("lessons", [])) for s in course.get("sections", [])
        )
        completed_lessons = len(enrollment.get("completed_lessons", []))
        is_completed = (
            enrollment.get("status") == "completed"
            or int(enrollment.get("progress_percentage", 0)) == 100
        ) and (total_lessons == 0 or completed_lessons >= total_lessons)

        if not is_completed:
            raise AppException(
                "Complete all required course lessons before requesting a certificate.",
                status.HTTP_400_BAD_REQUEST,
                "COURSE_INCOMPLETE",
            )

        # Verify required course quizzes are passed if any exist
        quizzes = await _find_all(db.quizzes, {"course_id": e_oid}, limit=50)
        for q in quizzes:
            attempts = await _find_all(
                db.quiz_attempts,
                {"quiz_id": q["_id"], "user_id": user_oid},
                limit=20,
            )
            if not any(a.get("passed") for a in attempts):
                raise AppException(
                    f"Pass required assessment '{q.get('title', 'Course Quiz')}' before claiming a certificate.",
                    status.HTTP_400_BAD_REQUEST,
                    "ASSESSMENT_INCOMPLETE",
                )

        return {
            "entity_title": course.get("title", "Course Completion"),
            "completion_date": enrollment.get("completed_at") or datetime.now(timezone.utc),
        }

    if certificate_type == "roadmap_completion":
        roadmap = await db.learning_roadmaps.find_one({"_id": e_oid})
        if not roadmap:
            raise AppException("Learning roadmap not found.", status.HTTP_404_NOT_FOUND, "ROADMAP_NOT_FOUND")
        if str(roadmap.get("user_id")) != user["id"]:
            raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")

        milestones = roadmap.get("milestones", [])
        all_done = bool(milestones) and all(
            m.get("completed") or m.get("status") == "completed" for m in milestones
        )
        if not (roadmap.get("status") == "completed" or int(roadmap.get("progress_percentage", 0)) == 100 or all_done):
            raise AppException(
                "Complete all mandatory roadmap milestones before claiming a certificate.",
                status.HTTP_400_BAD_REQUEST,
                "ROADMAP_INCOMPLETE",
            )
        return {
            "entity_title": roadmap.get("title") or roadmap.get("topic") or "Learning Roadmap",
            "completion_date": roadmap.get("updated_at") or datetime.now(timezone.utc),
        }

    if certificate_type == "skill_exchange":
        session = await db.exchange_sessions.find_one({"_id": e_oid})
        if not session:
            raise AppException("Exchange session not found.", status.HTTP_404_NOT_FOUND, "SESSION_NOT_FOUND")
        participants = [str(p) for p in (session.get("participant_ids") or [])]
        if user["id"] not in participants:
            raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
        if session.get("status") != "completed":
            raise AppException(
                "Skill exchange session must be verified as completed.",
                status.HTTP_400_BAD_REQUEST,
                "EXCHANGE_INCOMPLETE",
            )
        return {
            "entity_title": session.get("title") or "Skill Exchange Program",
            "completion_date": session.get("completed_at") or session.get("updated_at") or datetime.now(timezone.utc),
        }

    if certificate_type == "mentorship":
        session = await db.learning_sessions.find_one({"_id": e_oid})
        if not session:
            raise AppException("Mentorship session not found.", status.HTTP_404_NOT_FOUND, "SESSION_NOT_FOUND")
        participants = [str(p) for p in (session.get("participant_ids") or [])]
        if user["id"] not in participants:
            raise AppException("Access denied.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
        if session.get("status") != "completed":
            raise AppException(
                "Mentorship session must be completed before issuing a certificate.",
                status.HTTP_400_BAD_REQUEST,
                "MENTORSHIP_INCOMPLETE",
            )
        return {
            "entity_title": session.get("title") or "Mentorship Completion",
            "completion_date": session.get("updated_at") or datetime.now(timezone.utc),
        }

    raise AppException("Unsupported certificate type.", status.HTTP_400_BAD_REQUEST, "INVALID_CERTIFICATE_TYPE")


async def issue_certificate(
    user: Dict[str, Any],
    payload: CertificateIssueRequest,
) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    user_oid = parse_uuid(user["id"])

    existing = await db.certificates.find_one(
        {
            "user_id": user_oid,
            "certificate_type": payload.certificate_type,
            "entity_id": payload.entity_id,
            "status": "issued",
        }
    )
    if existing:
        raise AppException(
            message="A certificate has already been issued for this completed program.",
            status_code=status.HTTP_409_CONFLICT,
            error_code="CERTIFICATE_ALREADY_ISSUED",
        )

    eligibility = await _verify_eligibility(user, payload.certificate_type, payload.entity_id)

    now = datetime.now(timezone.utc)
    certificate_id = f"SSAI-{uuid.uuid4().hex[:12].upper()}"
    verification_code = secrets.token_urlsafe(16)

    doc = {
        "certificate_id": certificate_id,
        "verification_code": verification_code,
        "user_id": user_oid,
        "recipient_name_snapshot": user.get("full_name") or "SkillSwap Learner",
        "certificate_type": payload.certificate_type,
        "entity_id": payload.entity_id,
        "entity_title_snapshot": eligibility["entity_title"],
        "completion_date": eligibility["completion_date"],
        "issued_at": now,
        "issuer_name": "SkillSwap AI",
        "status": "issued",
        "revoked_at": None,
        "revocation_reason": None,
        "created_at": now,
    }
    res = await db.certificates.insert_one(doc)
    doc["_id"] = res.inserted_id

    await _log_certificate_audit(
        certificate_id=certificate_id,
        action="issued",
        actor_id=user["id"],
        details={"certificate_type": payload.certificate_type, "entity_id": payload.entity_id},
    )
    await create_notification(
        user_id=user_oid,
        notification_type="certificate",
        title="Certificate Issued!",
        message=f"Your certificate for '{eligibility['entity_title']}' is ready.",
        link="/dashboard/certificates",
    )
    return _serialize_certificate(doc)


async def list_user_certificates(user: Dict[str, Any]) -> List[Dict[str, Any]]:
    db = DatabaseService.get_db()
    docs = await _find_all(db.certificates, {"user_id": parse_uuid(user["id"])}, limit=200)
    docs.sort(key=lambda d: d.get("issued_at") or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    return [_serialize_certificate(d) for d in docs]


async def _find_certificate_for_user_or_admin(certificate_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    db = DatabaseService.get_db()
    doc = await db.certificates.find_one({"certificate_id": certificate_id})
    if not doc and is_valid_uuid(certificate_id):
        doc = await db.certificates.find_one({"_id": parse_uuid(certificate_id)})
    if not doc:
        raise AppException("Certificate not found.", status.HTTP_404_NOT_FOUND, "CERTIFICATE_NOT_FOUND")
    if str(doc["user_id"]) != user["id"] and user.get("role") != "admin":
        raise AppException("You do not have permission to access this certificate.", status.HTTP_403_FORBIDDEN, "FORBIDDEN")
    return doc


async def get_certificate_detail(certificate_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    doc = await _find_certificate_for_user_or_admin(certificate_id, user)
    return _serialize_certificate(doc)


async def download_certificate_pdf(certificate_id: str, user: Dict[str, Any]) -> Dict[str, Any]:
    doc = await _find_certificate_for_user_or_admin(certificate_id, user)
    serialized = _serialize_certificate(doc)
    settings = get_settings()
    base_url = settings.FRONTEND_URL.rstrip("/")
    verification_url = f"{base_url}/verify/{serialized['verification_code']}"
    pdf_bytes = generate_certificate_pdf_bytes(serialized, verification_url)
    await _log_certificate_audit(
        certificate_id=serialized["certificate_id"],
        action="downloaded",
        actor_id=user["id"],
    )
    return {
        "filename": f"{serialized['certificate_id']}.pdf",
        "pdf_bytes": pdf_bytes,
    }


async def revoke_certificate(
    certificate_id: str,
    reason: str,
    user: Dict[str, Any],
) -> Dict[str, Any]:
    if user.get("role") not in ("admin", "super_admin"):
        raise AppException(
            message="Only authorized administrators can revoke certificates.",
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="ADMIN_REQUIRED",
        )
    db = DatabaseService.get_db()
    doc = await db.certificates.find_one({"certificate_id": certificate_id})
    if not doc and is_valid_uuid(certificate_id):
        doc = await db.certificates.find_one({"_id": parse_uuid(certificate_id)})
    if not doc:
        raise AppException("Certificate not found.", status.HTTP_404_NOT_FOUND, "CERTIFICATE_NOT_FOUND")

    now = datetime.now(timezone.utc)
    await db.certificates.update_one(
        {"_id": doc["_id"]},
        {"$set": {"status": "revoked", "revoked_at": now, "revocation_reason": reason.strip()}},
    )
    updated = await db.certificates.find_one({"_id": doc["_id"]})
    await _log_certificate_audit(
        certificate_id=updated["certificate_id"],
        action="revoked",
        actor_id=user["id"],
        details={"reason": reason.strip()},
    )
    return _serialize_certificate(updated)


async def verify_certificate_by_code(verification_code: str) -> Dict[str, Any]:
    """Publicly verify a certificate without exposing private user data."""
    db = DatabaseService.get_db()
    doc = await db.certificates.find_one({"verification_code": verification_code})
    if not doc:
        return {
            "valid": False,
            "status": "invalid",
            "message": "No matching certificate record was found for this verification code.",
        }

    is_valid = doc.get("status") == "issued"
    issued_at = doc.get("issued_at")
    completion_date = doc.get("completion_date")
    revoked_at = doc.get("revoked_at")
    return {
        "valid": is_valid,
        "status": doc.get("status", "issued"),
        "certificate_id": doc.get("certificate_id", ""),
        "verification_code": doc.get("verification_code", ""),
        "recipient_name": doc.get("recipient_name_snapshot", ""),
        "program_title": doc.get("entity_title_snapshot", ""),
        "certificate_type": doc.get("certificate_type", ""),
        "issued_at": issued_at.isoformat() if hasattr(issued_at, "isoformat") else issued_at,
        "completion_date": completion_date.isoformat() if hasattr(completion_date, "isoformat") else completion_date,
        "issuer_name": doc.get("issuer_name", "SkillSwap AI"),
        "revoked_at": revoked_at.isoformat() if hasattr(revoked_at, "isoformat") else revoked_at,
        "revocation_reason": doc.get("revocation_reason"),
        "disclaimer": "Platform-issued completion certificate; not an accredited academic degree.",
    }
