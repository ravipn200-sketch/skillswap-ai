from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

from app.schemas.profile import LearningGoalSchema, TeachingSkillSchema


class DashboardStatsOut(BaseModel):
    enrolled_courses: int = 0
    learning_hours: float = 0.0
    skills_developing: int = 0
    completed_activities: int = 0
    has_activity_data: bool = False


class EnrolledCourseOut(BaseModel):
    id: str
    title: str
    instructor: str
    thumbnail: Optional[str] = None
    progress_percent: int = 0
    last_accessed: Optional[datetime] = None


class RoadmapPreviewOut(BaseModel):
    current_goal: str
    current_proficiency: str
    target_proficiency: str
    priority: str
    next_milestone: str


class SessionOut(BaseModel):
    id: str
    title: str
    session_type: str
    participant: str
    date_label: str
    time_label: str
    status: str


class NotificationOut(BaseModel):
    id: str
    title: str
    message: str
    created_at: Optional[datetime] = None
    is_read: bool = False


class DashboardOverviewOut(BaseModel):
    user_id: str
    full_name: str
    profile_image: Optional[str] = None
    onboarding_completed: bool = False
    profile_completion: int = 0
    stats: DashboardStatsOut
    enrolled_courses: List[EnrolledCourseOut] = []
    teaching_skills: List[TeachingSkillSchema] = []
    learning_goals: List[LearningGoalSchema] = []
    roadmap: Optional[RoadmapPreviewOut] = None
    upcoming_sessions: List[SessionOut] = []
    notifications: List[NotificationOut] = []
    unread_notifications_count: int = 0


class DailyActivityOut(BaseModel):
    day: str
    hours: float


class DashboardActivityOut(BaseModel):
    has_data: bool = False
    total_hours: float = 0.0
    weekly_hours: List[DailyActivityOut] = []


class RecommendedCourseOut(BaseModel):
    id: str
    title: str
    category: str
    difficulty: str
    duration: str
    instructor: str
    description: str
    is_demo: bool = True


class DashboardRecommendationsOut(BaseModel):
    is_demo: bool = True
    courses: List[RecommendedCourseOut] = []
