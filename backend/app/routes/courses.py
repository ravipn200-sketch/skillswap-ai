from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query, status

from app.core.csrf import verify_csrf_if_cookie_auth
from app.core.rate_limiter import course_write_rate_limiter
from app.routes.auth import get_current_user
from app.routes.skills import get_optional_user
from app.schemas.common import APIResponse
from app.schemas.course import (
    AssignmentCreateRequest,
    AssignmentOut,
    AssignmentSubmitRequest,
    CourseCreateRequest,
    CourseListOut,
    CourseOut,
    CourseSubmitRequest,
    CourseUpdateRequest,
    CurriculumOut,
    EnrollmentOut,
    InstructorOverviewOut,
    LessonCompleteRequest,
    QuizCreateRequest,
    QuizPublicOut,
    QuizResultOut,
    QuizSubmitRequest,
    ReviewCreateRequest,
    ReviewOut,
)
from app.services.course_service import (
    create_assignment,
    create_course,
    create_course_review,
    create_quiz,
    delete_course,
    enroll_in_course,
    get_course_curriculum,
    get_course_detail,
    get_course_quizzes,
    get_enrollment_by_id,
    get_instructor_overview,
    get_user_enrollments,
    list_assignments,
    list_course_reviews,
    list_courses,
    mark_lesson_complete,
    save_course_for_user,
    submit_assignment,
    submit_or_publish_course,
    submit_quiz,
    unsave_course_for_user,
    update_course,
    verify_course_creator_eligibility,
)
from app.utils.responses import success_response

router = APIRouter(tags=["Course Marketplace"])


@router.get("/courses", response_model=APIResponse[CourseListOut])
async def get_courses(
    q: str = Query(default="", max_length=120),
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    is_free: Optional[bool] = None,
    skill_id: Optional[str] = None,
    sort: str = Query(default="newest", pattern="^(newest|popular|rating)$"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=12, ge=1, le=50),
    current_user: Optional[dict] = Depends(get_optional_user),
):
    """List published courses with backend search, filtering, and pagination."""
    data = await list_courses(
        q=q,
        category=category,
        difficulty=difficulty,
        is_free=is_free,
        skill_id=skill_id,
        sort=sort,
        page=page,
        limit=limit,
        user_id=current_user["id"] if current_user else None,
    )
    return success_response(data=data, message="Courses fetched successfully")


@router.post(
    "/courses",
    response_model=APIResponse[CourseOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth), Depends(course_write_rate_limiter)],
)
async def create_new_course(
    payload: CourseCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Create a new draft course linked to an existing catalog skill."""
    data = await create_course(payload, current_user)
    return success_response(data=data, message="Course draft created")


@router.get("/courses/instructor-eligibility", response_model=APIResponse[Dict[str, Any]])
async def get_instructor_eligibility(
    skill_id: Optional[str] = Query(default=None),
    certificate_verification_code: Optional[str] = Query(default=None),
    current_user: dict = Depends(get_current_user),
):
    """Check whether the current user is genuine and holds a verified certificate to create a course."""
    from app.services.database_service import DatabaseService
    from app.db.id_utils import is_valid_uuid, parse_uuid

    skill_doc = None
    if skill_id and is_valid_uuid(skill_id):
        skill_doc = await DatabaseService.get_db().skills.find_one({"_id": parse_uuid(skill_id)})
    data = await verify_course_creator_eligibility(
        user=current_user,
        skill_doc=skill_doc,
        certificate_verification_code=certificate_verification_code,
    )
    return success_response(data=data, message="Instructor eligibility checked")


@router.get("/courses/{course_id}", response_model=APIResponse[CourseOut])
async def read_course(
    course_id: str,
    current_user: Optional[dict] = Depends(get_optional_user),
):
    """Fetch course details; protects unpublished drafts from unauthorized viewers."""
    data = await get_course_detail(course_id, user=current_user)
    return success_response(data=data, message="Course details fetched")


@router.put(
    "/courses/{course_id}",
    response_model=APIResponse[CourseOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def edit_course(
    course_id: str,
    payload: CourseUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Update a course (instructor owner or admin only)."""
    data = await update_course(course_id, payload, current_user)
    return success_response(data=data, message="Course updated")


@router.delete(
    "/courses/{course_id}",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def remove_course(
    course_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Delete a course (instructor owner or admin only)."""
    await delete_course(course_id, current_user)
    return success_response(data=None, message="Course deleted")


@router.post(
    "/courses/{course_id}/submit",
    response_model=APIResponse[CourseOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def submit_course(
    course_id: str,
    payload: CourseSubmitRequest,
    current_user: dict = Depends(get_current_user),
):
    """Submit a course for review or publish it."""
    data = await submit_or_publish_course(course_id, payload, current_user)
    return success_response(data=data, message="Course status updated")


@router.post(
    "/courses/{course_id}/enroll",
    response_model=APIResponse[EnrollmentOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def enroll_course(
    course_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Enroll the authenticated user in a published course."""
    data = await enroll_in_course(course_id, current_user)
    return success_response(data=data, message="Enrolled successfully")


@router.post(
    "/courses/{course_id}/save",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def save_course(
    course_id: str,
    current_user: dict = Depends(get_current_user),
):
    await save_course_for_user(course_id, current_user)
    return success_response(data=None, message="Course saved")


@router.delete(
    "/courses/{course_id}/save",
    response_model=APIResponse[None],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def unsave_course(
    course_id: str,
    current_user: dict = Depends(get_current_user),
):
    await unsave_course_for_user(course_id, current_user)
    return success_response(data=None, message="Course removed from saved")


@router.get("/courses/{course_id}/curriculum", response_model=APIResponse[CurriculumOut])
async def read_curriculum(
    course_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Fetch protected lesson curriculum (enrolled students or course instructor only)."""
    data = await get_course_curriculum(course_id, current_user)
    return success_response(data=data, message="Course curriculum fetched")


@router.get("/enrollments", response_model=APIResponse[List[EnrollmentOut]])
async def list_enrollments(current_user: dict = Depends(get_current_user)):
    """Return all course enrollments for the authenticated user."""
    data = await get_user_enrollments(current_user)
    return success_response(data=data, message="Enrollments fetched")


@router.get("/enrollments/{enrollment_id}", response_model=APIResponse[EnrollmentOut])
async def read_enrollment(
    enrollment_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Fetch a single enrollment owned by the authenticated user."""
    data = await get_enrollment_by_id(enrollment_id, current_user)
    return success_response(data=data, message="Enrollment fetched")


@router.post(
    "/lessons/{lesson_id}/complete",
    response_model=APIResponse[EnrollmentOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def complete_lesson(
    lesson_id: str,
    payload: LessonCompleteRequest,
    current_user: dict = Depends(get_current_user),
):
    """Mark a lesson complete and recalculate enrollment progress."""
    data = await mark_lesson_complete(lesson_id, payload.course_id, current_user)
    return success_response(data=data, message="Lesson marked complete")


@router.post(
    "/courses/{course_id}/quizzes",
    response_model=APIResponse[QuizPublicOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def add_quiz(
    course_id: str,
    payload: QuizCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Create a quiz for a course (instructor only)."""
    data = await create_quiz(course_id, payload, current_user)
    return success_response(data=data, message="Quiz created")


@router.get("/courses/{course_id}/quizzes", response_model=APIResponse[List[QuizPublicOut]])
async def read_quizzes(
    course_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Fetch course quizzes without exposing correct answers."""
    data = await get_course_quizzes(course_id, current_user)
    return success_response(data=data, message="Quizzes fetched")


@router.post(
    "/quizzes/{quiz_id}/submit",
    response_model=APIResponse[QuizResultOut],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def submit_quiz_attempt(
    quiz_id: str,
    payload: QuizSubmitRequest,
    current_user: dict = Depends(get_current_user),
):
    """Grade a quiz submission and return score, pass status, and explanations."""
    data = await submit_quiz(quiz_id, payload, current_user)
    return success_response(data=data, message="Quiz graded")


@router.post(
    "/assignments",
    response_model=APIResponse[AssignmentOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def add_assignment(
    payload: AssignmentCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Create an assignment for a course (instructor only)."""
    data = await create_assignment(payload, current_user)
    return success_response(data=data, message="Assignment created")


@router.get("/assignments", response_model=APIResponse[List[AssignmentOut]])
async def read_assignments(
    course_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
):
    """List assignments for a course or for all courses the user is enrolled in."""
    data = await list_assignments(course_id, current_user)
    return success_response(data=data, message="Assignments fetched")


@router.post(
    "/assignments/{assignment_id}/submit",
    response_model=APIResponse[Dict[str, Any]],
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def submit_assignment_work(
    assignment_id: str,
    payload: AssignmentSubmitRequest,
    current_user: dict = Depends(get_current_user),
):
    """Submit text or validated file metadata for an assignment."""
    data = await submit_assignment(assignment_id, payload, current_user)
    return success_response(data=data, message="Assignment submitted")


@router.get("/courses/{course_id}/reviews", response_model=APIResponse[List[ReviewOut]])
async def read_reviews(course_id: str):
    """List reviews for a course."""
    data = await list_course_reviews(course_id)
    return success_response(data=data, message="Reviews fetched")


@router.post(
    "/courses/{course_id}/reviews",
    response_model=APIResponse[ReviewOut],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def post_review(
    course_id: str,
    payload: ReviewCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Post a review for a course (enrolled students only, one review per user)."""
    data = await create_course_review(course_id, payload, current_user)
    return success_response(data=data, message="Review submitted")


@router.get("/instructor/overview", response_model=APIResponse[InstructorOverviewOut])
async def read_instructor_overview(current_user: dict = Depends(get_current_user)):
    """Return instructor course statistics and recent enrollments."""
    data = await get_instructor_overview(current_user)
    return success_response(data=data, message="Instructor overview fetched")
