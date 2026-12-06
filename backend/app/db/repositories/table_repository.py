from datetime import datetime, timezone
import uuid
from typing import Any, Dict, List, Optional, Type

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from app.db.base import GUID
from app.db.models import (
    AIConversation,
    AIMessage,
    AIQuiz,
    AIQuizAttempt,
    AIUsageLog,
    Achievement,
    AdminAuditLog,
    Assignment,
    AssignmentSubmission,
    Certificate,
    CertificateAuditLog,
    Community,
    CommunityComment,
    CommunityMember,
    CommunityPost,
    CommunityReaction,
    ContentReport,
    Course,
    CourseReview,
    EmailVerificationToken,
    Enrollment,
    ExchangeCycle,
    ExchangeFeedback,
    ExchangeMatch,
    ExchangePreference,
    ExchangeSession,
    LearningActivity,
    LearningRoadmap,
    LearningSession,
    MentorshipProfile,
    MentorshipRelationship,
    MentorshipRequest,
    MessageConversation,
    ModerationLog,
    Notification,
    PasswordResetToken,
    PlatformSetting,
    PrivateMessage,
    Quiz,
    QuizAttempt,
    RevokedToken,
    SavedCourse,
    SavedSkill,
    Skill,
    SkillProgress,
    User,
    UserAchievement,
    UserBlock,
    UserProfile,
)
from app.db.session import db_manager


TABLE_MODELS: Dict[str, Type[Any]] = {
    "users": User,
    "profiles": UserProfile,
    "user_profiles": UserProfile,
    "revoked_tokens": RevokedToken,
    "password_resets": PasswordResetToken,
    "email_verification_tokens": EmailVerificationToken,
    "skills": Skill,
    "saved_skills": SavedSkill,
    "courses": Course,
    "enrollments": Enrollment,
    "saved_courses": SavedCourse,
    "reviews": CourseReview,
    "course_reviews": CourseReview,
    "quizzes": Quiz,
    "quiz_attempts": QuizAttempt,
    "assignments": Assignment,
    "assignment_submissions": AssignmentSubmission,
    "skill_match_preferences": ExchangePreference,
    "exchange_preferences": ExchangePreference,
    "match_recommendations": ExchangeMatch,
    "exchange_matches": ExchangeMatch,
    "exchange_groups": ExchangeCycle,
    "exchange_cycles": ExchangeCycle,
    "exchange_sessions": ExchangeSession,
    "exchange_feedback": ExchangeFeedback,
    "ai_conversations": AIConversation,
    "ai_messages": AIMessage,
    "ai_usage_logs": AIUsageLog,
    "learning_roadmaps": LearningRoadmap,
    "ai_quizzes": AIQuiz,
    "ai_quiz_attempts": AIQuizAttempt,
    "communities": Community,
    "community_members": CommunityMember,
    "community_posts": CommunityPost,
    "community_comments": CommunityComment,
    "community_reactions": CommunityReaction,
    "mentorship_profiles": MentorshipProfile,
    "mentorship_requests": MentorshipRequest,
    "mentorship_relationships": MentorshipRelationship,
    "learning_sessions": LearningSession,
    "sessions": LearningSession,
    "message_conversations": MessageConversation,
    "messages": PrivateMessage,
    "notifications": Notification,
    "user_blocks": UserBlock,
    "content_reports": ContentReport,
    "moderation_logs": ModerationLog,
    "learning_activity": LearningActivity,
    "learning_activities": LearningActivity,
    "skill_progress": SkillProgress,
    "achievements": Achievement,
    "user_achievements": UserAchievement,
    "certificates": Certificate,
    "certificate_audit_logs": CertificateAuditLog,
    "admin_audit_logs": AdminAuditLog,
    "platform_settings": PlatformSetting,
}


class DuplicateRecordError(Exception):
    """Raised when a unique constraint is violated in PostgreSQL."""


class _InsertResult:
    def __init__(self, inserted_id: uuid.UUID) -> None:
        self.inserted_id = inserted_id


class _UpdateResult:
    def __init__(self, matched_count: int) -> None:
        self.matched_count = matched_count


class _DeleteResult:
    def __init__(self, deleted_count: int) -> None:
        self.deleted_count = deleted_count


class _AsyncCursor:
    def __init__(self, repo: "PostgresTableRepository", query: Dict[str, Any]) -> None:
        self._repo = repo
        self._query = query

    async def to_list(self, length: int = 1000) -> List[Dict[str, Any]]:
        return await self._repo._fetch_many(self._query, limit=length)


class PostgresTableRepository:
    """Async SQLAlchemy repository providing clean relational CRUD for a mapped ORM model."""

    def __init__(self, model_cls: Type[Any]) -> None:
        self.model_cls = model_cls
        self._mapper_cols = {
            c.key: c for c in model_cls.__table__.columns
        }
        # Map Python attribute names (e.g. metadata_json -> column 'metadata')
        self._attr_to_db = {
            prop.key: prop.columns[0].name
            for prop in model_cls.__mapper__.column_attrs
        }
        self._db_to_attr = {v: k for k, v in self._attr_to_db.items()}

    def _to_attr_name(self, key: str) -> Optional[str]:
        if key == "_id":
            return "id"
        if key in self._attr_to_db:
            return key
        if key in self._db_to_attr:
            return self._db_to_attr[key]
        return None

    def _coerce_value(self, attr: str, val: Any) -> Any:
        if val is None:
            return None
        db_col_name = self._attr_to_db.get(attr, attr)
        col = self._mapper_cols.get(db_col_name)
        if col is not None and isinstance(col.type, GUID):
            if isinstance(val, uuid.UUID):
                return val
            return uuid.UUID(str(val))
        if isinstance(val, uuid.UUID):
            return str(val)
        if isinstance(val, list):
            return [str(x) if isinstance(x, uuid.UUID) else x for x in val]
        if isinstance(val, dict):
            return {
                k: (str(v) if isinstance(v, uuid.UUID) else v)
                for k, v in val.items()
            }
        return val

    def _serialize_row(self, obj: Any) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for attr, db_name in self._attr_to_db.items():
            val = getattr(obj, attr)
            if isinstance(val, datetime) and val.tzinfo is None:
                val = val.replace(tzinfo=timezone.utc)
            if attr == "participant_ids" and isinstance(val, list):
                restored = []
                for item in val:
                    try:
                        restored.append(uuid.UUID(str(item)))
                    except ValueError:
                        restored.append(item)
                val = restored
            out[db_name] = val
            if attr != db_name:
                out[attr] = val
        if "id" in out:
            out["_id"] = out["id"]
        extra = out.pop("extra_data", None)
        if isinstance(extra, dict):
            for ek, ev in extra.items():
                if ek not in out:
                    out[ek] = ev
        return out

    def _build_stmt_filters(self, query: Dict[str, Any]):
        clauses = []
        python_filters: Dict[str, Any] = {}
        from app.db.base import JSONBCompat
        for k, v in (query or {}).items():
            attr = self._to_attr_name(k)
            if attr is None:
                python_filters[k] = v
                continue
            db_col_name = self._attr_to_db.get(attr, attr)
            col = self._mapper_cols.get(db_col_name)
            if col is not None and isinstance(col.type, JSONBCompat) and not isinstance(v, (list, dict)):
                python_filters[k] = v
                continue
            coerced = self._coerce_value(attr, v)
            clauses.append(getattr(self.model_cls, attr) == coerced)
        return clauses, python_filters

    @staticmethod
    def _match_py_filter(row_val: Any, target: Any) -> bool:
        if isinstance(row_val, list):
            return str(target) in [str(x) for x in row_val]
        if isinstance(target, uuid.UUID) or isinstance(row_val, uuid.UUID):
            return str(row_val) == str(target)
        return row_val == target

    async def _fetch_many(self, query: Dict[str, Any], limit: int = 1000) -> List[Dict[str, Any]]:
        if db_manager.session_factory is None:
            raise RuntimeError("Database session factory is not initialized.")
        clauses, py_filters = self._build_stmt_filters(query)
        stmt = select(self.model_cls)
        if clauses:
            stmt = stmt.where(*clauses)
        stmt = stmt.limit(limit)
        async with db_manager.session_factory() as session:
            res = await session.execute(stmt)
            rows = [self._serialize_row(r) for r in res.scalars().all()]
        if py_filters:
            rows = [
                r for r in rows
                if all(self._match_py_filter(r.get(fk), fv) for fk, fv in py_filters.items())
            ]
        return rows

    def find(self, query: Optional[Dict[str, Any]] = None) -> _AsyncCursor:
        return _AsyncCursor(self, query or {})

    async def find_one(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        rows = await self._fetch_many(query, limit=5)
        return rows[0] if rows else None

    async def insert_one(self, doc: Dict[str, Any]) -> _InsertResult:
        if db_manager.session_factory is None:
            raise RuntimeError("Database session factory is not initialized.")
        kwargs: Dict[str, Any] = {}
        extra: Dict[str, Any] = {}
        for k, v in doc.items():
            attr = self._to_attr_name(k)
            if attr is not None:
                kwargs[attr] = self._coerce_value(attr, v)
            elif "extra_data" in self._attr_to_db:
                extra[k] = str(v) if isinstance(v, uuid.UUID) else (v.isoformat() if isinstance(v, datetime) else v)
        if extra and "extra_data" in self._attr_to_db:
            kwargs["extra_data"] = extra
        if "id" not in kwargs or kwargs["id"] is None:
            kwargs["id"] = uuid.uuid4()

        obj = self.model_cls(**kwargs)
        async with db_manager.session_factory() as session:
            try:
                session.add(obj)
                await session.commit()
                await session.refresh(obj)
                return _InsertResult(obj.id)
            except IntegrityError as exc:
                await session.rollback()
                raise DuplicateRecordError(str(exc)) from exc

    async def update_one(
        self,
        query: Dict[str, Any],
        update: Dict[str, Any],
        upsert: bool = False,
    ) -> _UpdateResult:
        if db_manager.session_factory is None:
            raise RuntimeError("Database session factory is not initialized.")
        clauses, _ = self._build_stmt_filters(query)
        async with db_manager.session_factory() as session:
            stmt = select(self.model_cls).where(*clauses).limit(1)
            res = await session.execute(stmt)
            existing = res.scalar_one_or_none()
            if existing is not None:
                extra_updates: Dict[str, Any] = {}
                for k, v in (update.get("$set") or {}).items():
                    attr = self._to_attr_name(k)
                    if attr is not None:
                        setattr(existing, attr, self._coerce_value(attr, v))
                    elif "extra_data" in self._attr_to_db:
                        extra_updates[k] = str(v) if isinstance(v, uuid.UUID) else (v.isoformat() if isinstance(v, datetime) else v)
                if extra_updates and "extra_data" in self._attr_to_db:
                    cur_extra = dict(getattr(existing, "extra_data", None) or {})
                    cur_extra.update(extra_updates)
                    setattr(existing, "extra_data", cur_extra)
                await session.commit()
                return _UpdateResult(1)

            if upsert:
                merged = dict(query)
                merged.update(update.get("$setOnInsert") or {})
                merged.update(update.get("$set") or {})
                kwargs: Dict[str, Any] = {}
                for k, v in merged.items():
                    attr = self._to_attr_name(k)
                    if attr is not None:
                        kwargs[attr] = self._coerce_value(attr, v)
                if "id" not in kwargs or kwargs["id"] is None:
                    kwargs["id"] = uuid.uuid4()
                obj = self.model_cls(**kwargs)
                session.add(obj)
                await session.commit()
                return _UpdateResult(1)
            return _UpdateResult(0)

    async def delete_many(self, query: Dict[str, Any]) -> _DeleteResult:
        if db_manager.session_factory is None:
            raise RuntimeError("Database session factory is not initialized.")
        clauses, _ = self._build_stmt_filters(query)
        stmt = delete(self.model_cls)
        if clauses:
            stmt = stmt.where(*clauses)
        async with db_manager.session_factory() as session:
            res = await session.execute(stmt)
            await session.commit()
            return _DeleteResult(res.rowcount or 0)

    async def delete_one(self, query: Dict[str, Any]) -> _DeleteResult:
        return await self.delete_many(query)


class PostgresDatabaseAdapter:
    """Provides table repositories keyed by domain name."""

    def __init__(self) -> None:
        self._repos = {
            name: PostgresTableRepository(model)
            for name, model in TABLE_MODELS.items()
        }

    def __getattr__(self, name: str) -> PostgresTableRepository:
        if name in self._repos:
            return self._repos[name]
        raise AttributeError(f"Unknown database table repository: {name}")

    def __getitem__(self, name: str) -> PostgresTableRepository:
        return getattr(self, name)
