from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

ExchangeMode = Literal["direct", "circular"]
ProficiencyLevel = Literal["Beginner", "Intermediate", "Advanced", "Expert"]
MatchStatus = Literal[
    "suggested",
    "requested",
    "accepted",
    "rejected",
    "expired",
    "active",
    "completed",
    "cancelled",
    "reported",
]


class MatchWeights(BaseModel):
    skill: float = 0.40
    proficiency: float = 0.20
    availability: float = 0.15
    language: float = 0.10
    learning_format: float = 0.10
    reliability: float = 0.05


class MatchPreferencesUpdate(BaseModel):
    preferred_exchange_modes: Optional[List[ExchangeMode]] = None
    minimum_proficiency: Optional[ProficiencyLevel] = None
    preferred_languages: Optional[List[str]] = None
    available_days: Optional[List[str]] = None
    available_time_slots: Optional[List[str]] = None
    timezone: Optional[str] = Field(default=None, max_length=80)
    preferred_session_duration: Optional[str] = Field(default=None, max_length=40)
    preferred_learning_formats: Optional[List[str]] = None
    maximum_group_size: Optional[int] = Field(default=None, ge=3, le=6)
    matching_enabled: Optional[bool] = None


class MatchPreferencesOut(BaseModel):
    user_id: str
    preferred_exchange_modes: List[str] = ["direct", "circular"]
    minimum_proficiency: str = "Beginner"
    preferred_languages: List[str] = []
    available_days: List[str] = []
    available_time_slots: List[str] = []
    timezone: str = "UTC"
    preferred_session_duration: str = "60 minutes"
    preferred_learning_formats: List[str] = []
    maximum_group_size: int = 4
    matching_enabled: bool = True
    updated_at: Optional[datetime] = None


class ScoreBreakdownOut(BaseModel):
    skill_score: float
    proficiency_score: float
    availability_score: float
    language_score: float
    format_score: float
    reliability_score: float


class ParticipantSummaryOut(BaseModel):
    user_id: str
    full_name: str
    teaching_skills: List[str] = []
    learning_goals: List[str] = []
    languages: List[str] = []
    availability_days: List[str] = []


class DirectMatchOut(BaseModel):
    match_id: str
    participant_ids: List[str]
    participants: List[ParticipantSummaryOut] = []
    offered_skill_id: Optional[str] = None
    offered_skill_name: str
    requested_skill_id: Optional[str] = None
    requested_skill_name: str
    compatibility_score: float
    score_breakdown: ScoreBreakdownOut
    match_explanation: List[str] = []
    status: str
    acceptance_status: Dict[str, str] = {}
    created_at: datetime
    expires_at: Optional[datetime] = None


class CycleEdgeOut(BaseModel):
    from_user_id: str
    from_user_name: str
    to_user_id: str
    to_user_name: str
    skill_id: Optional[str] = None
    skill_name: str
    teacher_proficiency: str


class CircularExchangeOut(BaseModel):
    exchange_id: str
    participant_ids: List[str]
    participants: List[ParticipantSummaryOut] = []
    cycle_edges: List[CycleEdgeOut] = []
    skill_assignments: List[Dict[str, str]] = []
    compatibility_score: float
    score_breakdown: Optional[ScoreBreakdownOut] = None
    match_explanation: List[str] = []
    status: str
    acceptance_status: Dict[str, str] = {}
    created_at: datetime
    expires_at: Optional[datetime] = None


class AlternativeSuggestionsOut(BaseModel):
    missing_requirements: List[str] = []
    profile_improvements: List[str] = []
    related_skills: List[Dict[str, Any]] = []
    alternative_teachers: List[ParticipantSummaryOut] = []
    recommended_courses: List[Dict[str, Any]] = []


class DirectDiscoverResponse(BaseModel):
    matches: List[DirectMatchOut] = []
    alternatives: Optional[AlternativeSuggestionsOut] = None


class CircularDiscoverRequest(BaseModel):
    min_cycle_size: int = Field(default=3, ge=3, le=6)
    max_cycle_size: int = Field(default=4, ge=3, le=6)


class CircularDiscoverResponse(BaseModel):
    exchanges: List[CircularExchangeOut] = []
    alternatives: Optional[AlternativeSuggestionsOut] = None


class RespondRequest(BaseModel):
    decision: Literal["accept", "reject"]


class CancelOrReportRequest(BaseModel):
    action: Literal["cancel", "report"] = "cancel"
    reason: str = Field(default="", max_length=500)


class SessionCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=140)
    date_label: str = Field(..., min_length=2, max_length=60)
    time_label: str = Field(..., min_length=2, max_length=60)
    notes: str = Field(default="", max_length=500)


class ExchangeSessionOut(BaseModel):
    session_id: str
    exchange_id: str
    created_by: str
    title: str
    date_label: str
    time_label: str
    notes: str = ""
    status: str = "scheduled"
    created_at: datetime


class FeedbackCreateRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(default="", max_length=1000)
