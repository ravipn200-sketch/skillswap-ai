from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from zoneinfo import available_timezones
from pydantic import BaseModel, Field, field_validator, model_validator

_VALID_TIMEZONES = available_timezones() | {"UTC"}

CommunityVisibility = Literal["public", "private", "invite_only"]
CommunityRole = Literal["owner", "moderator", "member"]
PostType = Literal["general", "question", "resource", "showcase", "announcement"]
SessionType = Literal["one_to_one", "group", "mentorship", "community_study", "skill_exchange"]
ReportTargetType = Literal["user", "community", "post", "comment", "message"]
ReportReason = Literal["spam", "harassment", "inappropriate", "misleading", "impersonation", "other"]


class CommunityCreateRequest(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=10, max_length=1000)
    category: str = Field(..., min_length=2, max_length=60)
    related_skill_ids: List[str] = Field(default_factory=list)
    cover_image: Optional[str] = Field(default=None, max_length=1_500_000)
    visibility: CommunityVisibility = "public"
    rules: List[str] = Field(default_factory=list)
    require_approval: bool = False


class CommunityUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=100)
    description: Optional[str] = Field(default=None, min_length=10, max_length=1000)
    visibility: Optional[CommunityVisibility] = None
    rules: Optional[List[str]] = None
    require_approval: Optional[bool] = None
    archived: Optional[bool] = None


class ModeratorAssignRequest(BaseModel):
    user_id: str = Field(..., min_length=12, max_length=40)
    role: Literal["moderator", "member"] = "moderator"


class PostCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=160)
    content: str = Field(..., min_length=3, max_length=5000)
    post_type: PostType = "general"
    attachment_name: Optional[str] = Field(default=None, max_length=200)
    attachment_url: Optional[str] = Field(default=None, max_length=1000)


class PostUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=160)
    content: Optional[str] = Field(default=None, min_length=3, max_length=5000)
    pinned: Optional[bool] = None


class CommentCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    parent_comment_id: Optional[str] = Field(default=None, max_length=40)


class ReactionRequest(BaseModel):
    reaction_type: Literal["like", "helpful", "celebrate"] = "like"


class MentorProfileUpdate(BaseModel):
    is_active: Optional[bool] = None
    skills_mentored: Optional[List[str]] = None
    max_mentees: Optional[int] = Field(default=None, ge=1, le=50)
    preferred_session_duration: Optional[str] = Field(default=None, max_length=40)
    available_days: Optional[List[str]] = None
    available_time_slots: Optional[List[str]] = None
    timezone: Optional[str] = Field(default=None, max_length=80)
    mentorship_formats: Optional[List[str]] = None
    description: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("timezone")
    @classmethod
    def check_tz(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip() or "UTC"
        if cleaned not in _VALID_TIMEZONES:
            raise ValueError(f"Unsupported timezone '{cleaned}'.")
        return cleaned


class MentorshipRequestCreate(BaseModel):
    mentor_id: str = Field(..., min_length=12, max_length=40)
    skill_name: str = Field(..., min_length=1, max_length=100)
    message: str = Field(default="", max_length=1000)


class MentorshipRespondRequest(BaseModel):
    decision: Literal["accept", "reject"]


class LearningSessionCreateRequest(BaseModel):
    participant_ids: List[str] = Field(default_factory=list)
    title: str = Field(..., min_length=3, max_length=140)
    description: str = Field(default="", max_length=1000)
    session_type: SessionType = "mentorship"
    scheduled_start: datetime
    scheduled_end: datetime
    timezone: str = Field(default="UTC", max_length=80)
    meeting_url: Optional[str] = Field(default=None, max_length=500)

    @field_validator("timezone")
    @classmethod
    def validate_tz(cls, v: str) -> str:
        cleaned = v.strip() or "UTC"
        if cleaned not in _VALID_TIMEZONES:
            raise ValueError(f"Unsupported timezone '{cleaned}'.")
        return cleaned

    @model_validator(mode="after")
    def validate_range(self):
        start = self.scheduled_start
        end = self.scheduled_end
        if start.tzinfo is None:
            start = start.replace(tzinfo=None)
        if end.tzinfo is None:
            end = end.replace(tzinfo=None)
        if end <= start:
            raise ValueError("scheduled_end must be after scheduled_start.")
        return self


class LearningSessionUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=140)
    description: Optional[str] = Field(default=None, max_length=1000)
    meeting_url: Optional[str] = Field(default=None, max_length=500)
    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None


class ConversationStartRequest(BaseModel):
    recipient_id: str = Field(..., min_length=12, max_length=40)


class PrivateMessageSendRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=3000)


class ReportCreateRequest(BaseModel):
    target_type: ReportTargetType
    target_id: str = Field(..., min_length=12, max_length=40)
    reason: ReportReason = "inappropriate"
    details: str = Field(default="", max_length=1000)
