from typing import Literal, Optional
from pydantic import BaseModel, Field


ALLOWED_ACTIVITY_TYPES = (
    "course_enrolled",
    "lesson_started",
    "lesson_completed",
    "quiz_submitted",
    "assignment_submitted",
    "assignment_reviewed",
    "roadmap_milestone_completed",
    "skill_exchange_completed",
    "mentorship_completed",
    "learning_practice_completed",
)

ALLOWED_PROFICIENCY_LEVELS = ("beginner", "intermediate", "advanced", "expert")

ALLOWED_CERTIFICATE_TYPES = (
    "course_completion",
    "roadmap_completion",
    "skill_exchange",
    "mentorship",
)


class SkillProficiencyUpdateRequest(BaseModel):
    skill_id: str = Field(..., min_length=1, max_length=128)
    current_proficiency: Literal["beginner", "intermediate", "advanced", "expert"]
    target_proficiency: Optional[Literal["beginner", "intermediate", "advanced", "expert"]] = None
    notes: Optional[str] = Field(default=None, max_length=500)


class CertificateIssueRequest(BaseModel):
    certificate_type: Literal[
        "course_completion",
        "roadmap_completion",
        "skill_exchange",
        "mentorship",
    ]
    entity_id: str = Field(..., min_length=1, max_length=128)


class CertificateRevokeRequest(BaseModel):
    reason: str = Field(..., min_length=5, max_length=500)
