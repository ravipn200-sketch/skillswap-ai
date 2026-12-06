import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import ExtraDataMixin, GUID, Base, JSONBCompat, TimestampMixin, utcnow


class ExchangePreference(Base, TimestampMixin, ExtraDataMixin):
    __tablename__ = "exchange_preferences"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    is_open_to_exchange: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    preferred_mode: Mapped[str] = mapped_column(String(32), default="both", nullable=False)
    min_proficiency: Mapped[str] = mapped_column(String(32), default="beginner", nullable=False)
    preferred_languages: Mapped[List[Any]] = mapped_column(JSONBCompat(), default=list, nullable=False)
    availability_days: Mapped[List[Any]] = mapped_column(JSONBCompat(), default=list, nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="UTC", nullable=False)
    session_duration_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)


class ExchangeMatch(Base, TimestampMixin, ExtraDataMixin):
    __tablename__ = "exchange_matches"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    participant_ids: Mapped[List[Any]] = mapped_column(JSONBCompat(), default=list, nullable=False)
    requester_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    recipient_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    compatibility_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True, nullable=False)
    match_details: Mapped[Dict[str, Any]] = mapped_column(JSONBCompat(), default=dict, nullable=False)


class ExchangeCycle(Base, TimestampMixin, ExtraDataMixin):
    __tablename__ = "exchange_cycles"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    participant_ids: Mapped[List[Any]] = mapped_column(JSONBCompat(), default=list, nullable=False)
    edges: Mapped[List[Any]] = mapped_column(JSONBCompat(), default=list, nullable=False)
    acceptances: Mapped[Dict[str, Any]] = mapped_column(JSONBCompat(), default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="proposed", index=True, nullable=False)
    compatibility_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class ExchangeSession(Base, TimestampMixin, ExtraDataMixin):
    __tablename__ = "exchange_sessions"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    exchange_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    exchange_type: Mapped[str] = mapped_column(String(32), default="direct", nullable=False)
    participant_ids: Mapped[List[Any]] = mapped_column(JSONBCompat(), default=list, nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="Skill Exchange Session", nullable=False)
    scheduled_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    scheduled_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    timezone: Mapped[str] = mapped_column(String(64), default="UTC", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="scheduled", index=True, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class ExchangeFeedback(Base):
    __tablename__ = "exchange_feedback"
    __table_args__ = (UniqueConstraint("exchange_id", "user_id", name="uq_exchange_feedback_ex_user"),)

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    exchange_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AIConversation(Base, TimestampMixin):
    __tablename__ = "ai_conversations"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), default="New Conversation", nullable=False)
    topic: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)


class AIMessage(Base):
    __tablename__ = "ai_messages"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("ai_conversations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AIUsageLog(Base):
    __tablename__ = "ai_usage_logs"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    token_usage: Mapped[Any] = mapped_column(JSONBCompat(), default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="success", nullable=False)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True, nullable=False)
    extra_data: Mapped[Dict[str, Any]] = mapped_column(JSONBCompat(), default=dict, nullable=False)


class LearningRoadmap(Base, TimestampMixin, ExtraDataMixin):
    __tablename__ = "learning_roadmaps"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    skill_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    title: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    topic: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    target_level: Mapped[str] = mapped_column(String(40), default="intermediate", nullable=False)
    milestones: Mapped[List[Any]] = mapped_column(JSONBCompat(), default=list, nullable=False)
    progress_percentage: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)


class AIQuiz(Base, ExtraDataMixin):
    __tablename__ = "ai_quizzes"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    topic: Mapped[str] = mapped_column(String(150), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(32), default="intermediate", nullable=False)
    questions: Mapped[List[Any]] = mapped_column(JSONBCompat(), default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AIQuizAttempt(Base, ExtraDataMixin):
    __tablename__ = "ai_quiz_attempts"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    quiz_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("ai_quizzes.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    score_percentage: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    correct_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
