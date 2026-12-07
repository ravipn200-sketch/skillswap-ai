from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator
import uuid

CourseStatus = Literal["draft", "pending_review", "published", "rejected", "archived"]
CourseDifficulty = Literal["Beginner", "Intermediate", "Advanced", "All Levels"]
QuestionType = Literal["multiple_choice", "multiple_answer", "true_false", "short_answer"]


class LessonResourceSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    resource_type: Literal["pdf", "link", "document"] = "link"
    url: str = Field(..., min_length=1, max_length=500)


class LessonSchema(BaseModel):
    lesson_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str = Field(..., min_length=2, max_length=140)
    content_type: Literal["video", "text", "mixed"] = "text"
    video_url: Optional[str] = Field(default=None, max_length=500)
    text_content: str = Field(default="", max_length=15000)
    duration_minutes: int = Field(default=10, ge=1, le=600)
    resources: List[LessonResourceSchema] = Field(default_factory=list)


class SectionSchema(BaseModel):
    section_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str = Field(..., min_length=2, max_length=140)
    lessons: List[LessonSchema] = Field(default_factory=list)


class CourseCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=140)
    short_description: str = Field(..., min_length=10, max_length=280)
    full_description: str = Field(..., min_length=20, max_length=5000)
    thumbnail_url: Optional[str] = Field(default=None, max_length=1_500_000)
    skill_id: str = Field(..., min_length=12, max_length=40)
    category: str = Field(..., min_length=2, max_length=60)
    subcategory: str = Field(default="", max_length=60)
    difficulty: CourseDifficulty = "Beginner"
    language: str = Field(default="English", min_length=2, max_length=40)
    prerequisites: List[str] = Field(default_factory=list)
    learning_outcomes: List[str] = Field(default_factory=list)
    target_level: str = Field(default="Beginner", max_length=40)
    estimated_duration: str = Field(default="4 weeks", max_length=60)
    price: float = Field(default=0.0, ge=0.0, le=10000.0)
    currency: str = Field(default="USD", max_length=10)
    is_free: bool = True
    sections: List[SectionSchema] = Field(default_factory=list)
    visibility: Literal["public", "private"] = "public"
    certificate_verification_code: Optional[str] = Field(default=None, max_length=120)


class CourseUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=140)
    short_description: Optional[str] = Field(default=None, min_length=10, max_length=280)
    full_description: Optional[str] = Field(default=None, min_length=20, max_length=5000)
    thumbnail_url: Optional[str] = Field(default=None, max_length=1_500_000)
    skill_id: Optional[str] = Field(default=None, min_length=12, max_length=40)
    category: Optional[str] = Field(default=None, min_length=2, max_length=60)
    subcategory: Optional[str] = Field(default=None, max_length=60)
    difficulty: Optional[CourseDifficulty] = None
    language: Optional[str] = Field(default=None, min_length=2, max_length=40)
    prerequisites: Optional[List[str]] = None
    learning_outcomes: Optional[List[str]] = None
    target_level: Optional[str] = Field(default=None, max_length=40)
    estimated_duration: Optional[str] = Field(default=None, max_length=60)
    price: Optional[float] = Field(default=None, ge=0.0, le=10000.0)
    is_free: Optional[bool] = None
    sections: Optional[List[SectionSchema]] = None
    status: Optional[CourseStatus] = None
    visibility: Optional[Literal["public", "private"]] = None


class CourseSubmitRequest(BaseModel):
    action: Literal["submit_review", "publish"] = "publish"


class CourseOut(BaseModel):
    course_id: str
    instructor_id: str
    instructor_name: str
    title: str
    slug: str
    short_description: str
    full_description: str
    thumbnail_url: Optional[str] = None
    skill_id: str
    skill_name: str
    category: str
    subcategory: str = ""
    difficulty: str
    language: str
    prerequisites: List[str] = []
    learning_outcomes: List[str] = []
    target_level: str = "Beginner"
    estimated_duration: str
    price: float = 0.0
    currency: str = "USD"
    is_free: bool = True
    lesson_count: int = 0
    status: str
    visibility: str = "public"
    enrollment_count: int = 0
    average_rating: Optional[float] = None
    review_count: int = 0
    is_saved: bool = False
    is_enrolled: bool = False
    creator_verified: bool = False
    verification_method: str = "unverified"
    verified_certificate_id: Optional[str] = None
    published_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class CourseListOut(BaseModel):
    items: List[CourseOut]
    total: int
    page: int
    limit: int
    total_pages: int


class CurriculumOut(BaseModel):
    course_id: str
    title: str
    sections: List[SectionSchema]


class EnrollmentOut(BaseModel):
    enrollment_id: str
    user_id: str
    course_id: str
    course_title: str = ""
    instructor_name: str = ""
    thumbnail_url: Optional[str] = None
    enrolled_at: Optional[datetime] = None
    status: str = "active"
    completed_lessons: List[str] = []
    total_lessons: int = 0
    progress_percentage: int = 0
    last_accessed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class LessonCompleteRequest(BaseModel):
    course_id: str = Field(..., min_length=12, max_length=40)


class QuizQuestionCreate(BaseModel):
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question_type: QuestionType = "multiple_choice"
    prompt: str = Field(..., min_length=3, max_length=500)
    options: List[str] = Field(default_factory=list)
    correct_answers: List[str] = Field(..., min_length=1)
    explanation: str = Field(default="", max_length=500)


class QuizCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=140)
    instructions: str = Field(default="", max_length=1000)
    pass_score: int = Field(default=70, ge=1, le=100)
    questions: List[QuizQuestionCreate] = Field(..., min_length=1)


class QuizQuestionPublic(BaseModel):
    question_id: str
    question_type: QuestionType
    prompt: str
    options: List[str] = []


class QuizPublicOut(BaseModel):
    quiz_id: str
    course_id: str
    title: str
    instructions: str = ""
    pass_score: int = 70
    questions: List[QuizQuestionPublic] = []


class QuizSubmitRequest(BaseModel):
    answers: Dict[str, Any]


class QuizResultOut(BaseModel):
    attempt_id: str
    quiz_id: str
    score_percent: int
    passed: bool
    correct_count: int
    total_questions: int
    explanations: Dict[str, str] = {}
    submitted_at: datetime


class AssignmentCreateRequest(BaseModel):
    course_id: str = Field(..., min_length=12, max_length=40)
    title: str = Field(..., min_length=3, max_length=140)
    instructions: str = Field(..., min_length=5, max_length=2000)
    due_date: Optional[datetime] = None
    accepted_file_types: List[str] = Field(default_factory=lambda: [".pdf", ".txt", ".zip", ".png", ".jpg"])
    max_file_size_mb: int = Field(default=10, ge=1, le=50)
    allow_resubmission: bool = True


class AssignmentSubmitRequest(BaseModel):
    text_response: str = Field(default="", max_length=10000)
    file_name: Optional[str] = Field(default=None, max_length=200)
    file_size_bytes: Optional[int] = Field(default=None, ge=0)
    file_url: Optional[str] = Field(default=None, max_length=1000)


class AssignmentOut(BaseModel):
    assignment_id: str
    course_id: str
    title: str
    instructions: str
    due_date: Optional[datetime] = None
    accepted_file_types: List[str] = []
    max_file_size_mb: int = 10
    allow_resubmission: bool = True
    submission: Optional[Dict[str, Any]] = None


class ReviewCreateRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(..., min_length=5, max_length=1500)

    @field_validator("comment")
    @classmethod
    def clean_comment(cls, v: str) -> str:
        return v.strip()


class ReviewOut(BaseModel):
    review_id: str
    course_id: str
    user_id: str
    reviewer_name: str
    rating: int
    comment: str
    instructor_response: Optional[str] = None
    created_at: datetime


class InstructorOverviewOut(BaseModel):
    total_courses: int = 0
    published_courses: int = 0
    draft_courses: int = 0
    total_enrollments: int = 0
    average_completion_rate: int = 0
    courses: List[CourseOut] = []
    recent_enrollments: List[EnrollmentOut] = []
