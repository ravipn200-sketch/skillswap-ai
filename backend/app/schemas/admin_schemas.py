from typing import Literal, Optional
from pydantic import BaseModel, Field


class AdminReasonRequest(BaseModel):
    reason: str = Field(..., min_length=5, max_length=500)


class AdminRoleChangeRequest(BaseModel):
    role: Literal["student", "learner", "instructor", "moderator", "admin", "super_admin"]
    reason: str = Field(..., min_length=5, max_length=500)


class AdminSkillApproveRequest(BaseModel):
    reason: Optional[str] = Field(default="Approved by administrator", max_length=500)
    verified: bool = True
    canonical_skill_id: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = Field(default=None, max_length=1000)


class AdminSkillRejectRequest(BaseModel):
    reason: str = Field(..., min_length=5, max_length=500)


class AdminCourseApproveRequest(BaseModel):
    reason: Optional[str] = Field(default="Approved and published", max_length=500)


class AdminCourseRejectRequest(BaseModel):
    reason: str = Field(..., min_length=5, max_length=500)
    status_target: Literal["rejected", "changes_requested", "archived"] = "rejected"


class AdminReportAssignRequest(BaseModel):
    moderator_id: Optional[str] = None


class AdminReportResolveRequest(BaseModel):
    status: Literal["under_review", "resolved", "dismissed"]
    resolution_notes: str = Field(..., min_length=3, max_length=1000)
    action_taken: Literal["none", "remove_content", "warn_user", "restrict_user", "suspend_user"] = "none"


class AdminCommunityStatusRequest(BaseModel):
    status: Literal["active", "suspended", "archived"]
    reason: str = Field(..., min_length=3, max_length=500)


class AdminAIConfigUpdateRequest(BaseModel):
    daily_message_limit: int = Field(..., ge=1, le=500)
