from datetime import datetime
from typing import List, Literal, Optional
from zoneinfo import available_timezones
from pydantic import BaseModel, Field, field_validator

ProficiencyLevel = Literal["Beginner", "Intermediate", "Advanced", "Expert"]
PriorityLevel = Literal["Low", "Medium", "High"]

_VALID_TIMEZONES = available_timezones() | {"UTC"}


def _dedupe_strings(items: List[str]) -> List[str]:
    seen = set()
    result: List[str] = []
    for item in items:
        cleaned = item.strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


class TeachingSkillSchema(BaseModel):
    skill_name: str = Field(..., min_length=1, max_length=80)
    category: str = Field(..., min_length=1, max_length=60)
    description: str = Field(default="", max_length=500)
    proficiency_level: ProficiencyLevel = "Intermediate"
    teaching_experience: str = Field(default="", max_length=200)
    willing_to_teach_levels: List[str] = Field(default_factory=lambda: ["Beginner"])

    @field_validator("skill_name", "category", "description", "teaching_experience")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class LearningGoalSchema(BaseModel):
    skill_name: str = Field(..., min_length=1, max_length=80)
    current_proficiency: ProficiencyLevel = "Beginner"
    target_proficiency: ProficiencyLevel = "Intermediate"
    priority: PriorityLevel = "Medium"
    description: str = Field(default="", max_length=500)
    preferred_duration: str = Field(default="4-8 weeks", max_length=80)

    @field_validator("skill_name", "description", "preferred_duration")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class LanguageEntrySchema(BaseModel):
    language: str = Field(..., min_length=1, max_length=60)
    proficiency: str = Field(default="Conversational", max_length=40)

    @field_validator("language", "proficiency")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class AvailabilitySchema(BaseModel):
    days: List[str] = Field(default_factory=list)
    time_slots: List[str] = Field(default_factory=list)
    timezone: str = Field(default="UTC", max_length=80)
    weekly_hours: int = Field(default=5, ge=1, le=80)
    session_duration: str = Field(default="60 minutes", max_length=40)

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        cleaned = value.strip() or "UTC"
        if cleaned not in _VALID_TIMEZONES:
            raise ValueError(f"Unsupported timezone '{cleaned}'. Use a valid IANA timezone.")
        return cleaned


class LearningPreferencesSchema(BaseModel):
    formats: List[str] = Field(default_factory=list)
    experience_preference: str = Field(default="", max_length=200)
    preferred_session_duration: str = Field(default="60 minutes", max_length=40)
    learning_goals_summary: str = Field(default="", max_length=600)


class ProfileUpdateRequest(BaseModel):
    """Partial or full profile update used to save onboarding progress."""

    full_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    biography: Optional[str] = Field(default=None, max_length=600)
    profile_image: Optional[str] = Field(default=None, max_length=1_500_000)
    country: Optional[str] = Field(default=None, max_length=80)
    city: Optional[str] = Field(default=None, max_length=80)
    education: Optional[str] = Field(default=None, max_length=120)
    profession: Optional[str] = Field(default=None, max_length=120)
    interests: Optional[List[str]] = None
    teaching_skills: Optional[List[TeachingSkillSchema]] = None
    learning_goals: Optional[List[LearningGoalSchema]] = None
    languages: Optional[List[LanguageEntrySchema]] = None
    availability: Optional[AvailabilitySchema] = None
    learning_preferences: Optional[LearningPreferencesSchema] = None
    current_step: Optional[int] = Field(default=None, ge=1, le=7)

    @field_validator("interests")
    @classmethod
    def dedupe_interests(cls, value: Optional[List[str]]) -> Optional[List[str]]:
        if value is None:
            return None
        return _dedupe_strings(value)

    @field_validator("teaching_skills")
    @classmethod
    def dedupe_teaching_skills(
        cls, value: Optional[List[TeachingSkillSchema]]
    ) -> Optional[List[TeachingSkillSchema]]:
        if value is None:
            return None
        seen = set()
        unique: List[TeachingSkillSchema] = []
        for item in value:
            key = item.skill_name.lower()
            if key not in seen:
                seen.add(key)
                unique.append(item)
        return unique

    @field_validator("learning_goals")
    @classmethod
    def dedupe_learning_goals(
        cls, value: Optional[List[LearningGoalSchema]]
    ) -> Optional[List[LearningGoalSchema]]:
        if value is None:
            return None
        seen = set()
        unique: List[LearningGoalSchema] = []
        for item in value:
            key = item.skill_name.lower()
            if key not in seen:
                seen.add(key)
                unique.append(item)
        return unique

    @field_validator("languages")
    @classmethod
    def dedupe_languages(
        cls, value: Optional[List[LanguageEntrySchema]]
    ) -> Optional[List[LanguageEntrySchema]]:
        if value is None:
            return None
        seen = set()
        unique: List[LanguageEntrySchema] = []
        for item in value:
            key = item.language.lower()
            if key not in seen:
                seen.add(key)
                unique.append(item)
        return unique


class ProfileOut(BaseModel):
    id: str
    user_id: str
    full_name: str
    biography: str = ""
    profile_image: Optional[str] = None
    country: str = ""
    city: str = ""
    education: str = ""
    profession: str = ""
    interests: List[str] = []
    teaching_skills: List[TeachingSkillSchema] = []
    learning_goals: List[LearningGoalSchema] = []
    languages: List[LanguageEntrySchema] = []
    availability: AvailabilitySchema = Field(default_factory=AvailabilitySchema)
    learning_preferences: LearningPreferencesSchema = Field(
        default_factory=LearningPreferencesSchema
    )
    current_step: int = 1
    onboarding_completed: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class OnboardingStatusOut(BaseModel):
    user_id: str
    onboarding_completed: bool
    current_step: int
