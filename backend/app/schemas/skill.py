from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, field_validator

SKILL_CATEGORIES = [
    "Technology",
    "Business & Finance",
    "Creative Arts & Design",
    "Languages",
    "Academic Subjects",
    "Practical & Life Skills",
    "Professional Development",
    "Personal Development",
    "Sports & Fitness",
    "Science & Research",
    "Music & Performing Arts",
    "Other & Custom Skills",
]

DifficultyLevel = Literal["Beginner", "Intermediate", "Advanced", "All Levels"]


class SkillOut(BaseModel):
    skill_id: str
    name: str
    normalized_name: str
    description: str
    category: str
    subcategory: str = ""
    tags: List[str] = []
    difficulty_level: str
    supported_proficiency_levels: List[str] = []
    prerequisites: List[str] = []
    learning_outcomes: List[str] = []
    is_custom: bool = False
    is_verified: bool = True
    moderation_status: str = "approved"
    learner_count: int = 0
    teacher_count: int = 0
    is_saved: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class SkillCategoryOut(BaseModel):
    name: str
    slug: str
    description: str
    skill_count: int = 0


class SkillListOut(BaseModel):
    items: List[SkillOut]
    total: int
    page: int
    limit: int
    total_pages: int


class CustomSkillCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    category: str = Field(..., min_length=2, max_length=60)
    subcategory: str = Field(default="", max_length=60)
    description: str = Field(..., min_length=10, max_length=600)
    difficulty_level: DifficultyLevel = "Beginner"
    tags: List[str] = Field(default_factory=list, max_length=10)

    @field_validator("name", "subcategory", "description")
    @classmethod
    def sanitize_text(cls, value: str) -> str:
        return " ".join(value.strip().split())

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        cleaned = value.strip()
        if cleaned not in SKILL_CATEGORIES:
            raise ValueError(f"Category must be one of: {', '.join(SKILL_CATEGORIES)}")
        return cleaned

    @field_validator("tags")
    @classmethod
    def clean_tags(cls, value: List[str]) -> List[str]:
        seen = set()
        cleaned: List[str] = []
        for tag in value:
            t = tag.strip().lower()
            if t and t not in seen:
                seen.add(t)
                cleaned.append(t[:30])
        return cleaned


class AddToLearningRequest(BaseModel):
    current_proficiency: Literal["Beginner", "Intermediate", "Advanced", "Expert"] = "Beginner"
    target_proficiency: Literal["Beginner", "Intermediate", "Advanced", "Expert"] = "Intermediate"
    priority: Literal["Low", "Medium", "High"] = "Medium"
    description: str = Field(default="", max_length=500)
    preferred_duration: str = Field(default="4-8 weeks", max_length=80)


class AddToTeachingRequest(BaseModel):
    proficiency_level: Literal["Beginner", "Intermediate", "Advanced", "Expert"] = "Intermediate"
    description: str = Field(default="", max_length=500)
    teaching_experience: str = Field(default="", max_length=200)
    willing_to_teach_levels: List[str] = Field(default_factory=lambda: ["Beginner", "Intermediate"])
