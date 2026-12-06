from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

TeachingStyle = Literal[
    "beginner_friendly",
    "step_by_step",
    "practical_examples",
    "socratic",
    "exam_prep",
    "quick_revision",
]

ProficiencyLevel = Literal["Beginner", "Intermediate", "Advanced", "Expert"]
QuestionType = Literal["multiple_choice", "multiple_answer", "true_false", "short_answer"]


class AIStatusOut(BaseModel):
    configured: bool
    provider: str
    model: str
    daily_limit: int
    daily_used: int = 0
    message: str


class ConversationCreateRequest(BaseModel):
    title: str = Field(default="New Learning Session", min_length=1, max_length=120)
    skill_id: Optional[str] = Field(default=None, max_length=40)
    learning_context: str = Field(default="", max_length=500)


class ConversationRenameRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)


class ConversationOut(BaseModel):
    conversation_id: str
    user_id: str
    title: str
    skill_id: Optional[str] = None
    learning_context: str = ""
    created_at: datetime
    updated_at: datetime


class MessageSendRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=4000)
    teaching_style: TeachingStyle = "beginner_friendly"
    language: str = Field(default="English", max_length=40)
    proficiency: ProficiencyLevel = "Beginner"
    regenerate_last: bool = False


class MessageOut(BaseModel):
    message_id: str
    conversation_id: str
    user_id: str
    role: Literal["user", "assistant"]
    content: str
    model: Optional[str] = None
    token_usage: Optional[Dict[str, int]] = None
    created_at: datetime


class MilestoneSchema(BaseModel):
    milestone_id: str
    title: str = Field(..., min_length=2, max_length=160)
    description: str = Field(default="", max_length=1000)
    learning_objectives: List[str] = Field(default_factory=list)
    prerequisites: List[str] = Field(default_factory=list)
    estimated_duration: str = Field(default="1 week", max_length=60)
    recommended_lessons: List[str] = Field(default_factory=list)
    practice_tasks: List[str] = Field(default_factory=list)
    project: str = Field(default="", max_length=400)
    completion_criteria: str = Field(default="", max_length=400)
    status: Literal["pending", "in_progress", "completed"] = "pending"


class RoadmapGenerateRequest(BaseModel):
    skill_name: str = Field(..., min_length=2, max_length=100)
    skill_id: Optional[str] = Field(default=None, max_length=40)
    current_level: ProficiencyLevel = "Beginner"
    target_level: ProficiencyLevel = "Intermediate"
    weekly_hours: int = Field(default=6, ge=1, le=60)
    estimated_duration: str = Field(default="8 weeks", max_length=60)
    learning_style: str = Field(default="Balanced (Courses + Practice)", max_length=80)
    language: str = Field(default="English", max_length=40)


class RoadmapSaveRequest(BaseModel):
    skill_name: str = Field(..., min_length=2, max_length=100)
    skill_id: Optional[str] = Field(default=None, max_length=40)
    current_level: ProficiencyLevel = "Beginner"
    target_level: ProficiencyLevel = "Intermediate"
    estimated_duration: str = Field(default="8 weeks", max_length=60)
    weekly_hours: int = Field(default=6, ge=1, le=60)
    milestones: List[MilestoneSchema] = Field(..., min_length=1)
    recommended_resources: List[Dict[str, str]] = Field(default_factory=list)


class RoadmapUpdateRequest(BaseModel):
    milestones: Optional[List[MilestoneSchema]] = None
    status: Optional[Literal["active", "completed", "archived"]] = None


class RoadmapOut(BaseModel):
    roadmap_id: str
    user_id: str
    skill_id: Optional[str] = None
    skill_name: str
    current_level: str
    target_level: str
    estimated_duration: str
    weekly_hours: int
    milestones: List[MilestoneSchema] = []
    recommended_resources: List[Dict[str, str]] = []
    progress_percentage: int = 0
    status: str = "active"
    created_at: datetime
    updated_at: datetime


class AIQuizGenerateRequest(BaseModel):
    skill_name: str = Field(..., min_length=2, max_length=100)
    topic: str = Field(..., min_length=2, max_length=140)
    difficulty: Literal["Beginner", "Intermediate", "Advanced"] = "Beginner"
    num_questions: int = Field(default=5, ge=1, le=15)
    question_types: List[QuestionType] = Field(
        default_factory=lambda: ["multiple_choice", "true_false"]
    )
    course_context: str = Field(default="", max_length=300)


class AIQuizQuestionPublic(BaseModel):
    question_id: str
    question_type: QuestionType
    prompt: str
    options: List[str] = []


class AIQuizPublicOut(BaseModel):
    quiz_id: str
    skill_name: str
    topic: str
    difficulty: str
    title: str
    instructions: str
    pass_score: int = 70
    questions: List[AIQuizQuestionPublic] = []
    created_at: datetime


class AIQuizSubmitRequest(BaseModel):
    answers: Dict[str, Any]


class AIQuizResultOut(BaseModel):
    attempt_id: str
    quiz_id: str
    topic: str
    score_percent: int
    passed: bool
    correct_count: int
    total_questions: int
    explanations: Dict[str, str] = {}
    correct_answers: Dict[str, List[str]] = {}
    submitted_at: datetime
