import apiClient from './apiClient';

export async function fetchCourses(params = {}) {
  const response = await apiClient.get('/courses', { params });
  return response.data?.data;
}

export async function fetchCourseDetail(courseId) {
  const response = await apiClient.get(`/courses/${courseId}`);
  return response.data?.data;
}

export async function checkInstructorEligibility(params = {}) {
  const response = await apiClient.get('/courses/instructor-eligibility', { params });
  return response.data?.data;
}

export async function createCourse(payload) {
  const response = await apiClient.post('/courses', payload);
  return response.data?.data;
}

export async function updateCourse(courseId, payload) {
  const response = await apiClient.put(`/courses/${courseId}`, payload);
  return response.data?.data;
}

export async function submitOrPublishCourse(courseId, action = 'publish') {
  const response = await apiClient.post(`/courses/${courseId}/submit`, { action });
  return response.data?.data;
}

export async function enrollInCourse(courseId) {
  const response = await apiClient.post(`/courses/${courseId}/enroll`);
  return response.data?.data;
}

export async function saveCourse(courseId) {
  const response = await apiClient.post(`/courses/${courseId}/save`);
  return response.data;
}

export async function unsaveCourse(courseId) {
  const response = await apiClient.delete(`/courses/${courseId}/save`);
  return response.data;
}

export async function fetchCourseCurriculum(courseId) {
  const response = await apiClient.get(`/courses/${courseId}/curriculum`);
  return response.data?.data;
}

export async function fetchEnrollments() {
  const response = await apiClient.get('/enrollments');
  return response.data?.data;
}

export async function markLessonComplete(lessonId, courseId) {
  const response = await apiClient.post(`/lessons/${lessonId}/complete`, { course_id: courseId });
  return response.data?.data;
}

export async function fetchCourseQuizzes(courseId) {
  const response = await apiClient.get(`/courses/${courseId}/quizzes`);
  return response.data?.data;
}

export async function createQuiz(courseId, payload) {
  const response = await apiClient.post(`/courses/${courseId}/quizzes`, payload);
  return response.data?.data;
}

export async function submitQuiz(quizId, answers) {
  const response = await apiClient.post(`/quizzes/${quizId}/submit`, { answers });
  return response.data?.data;
}

export async function fetchAssignments(courseId) {
  const response = await apiClient.get('/assignments', {
    params: courseId ? { course_id: courseId } : {},
  });
  return response.data?.data;
}

export async function createAssignment(payload) {
  const response = await apiClient.post('/assignments', payload);
  return response.data?.data;
}

export async function submitAssignment(assignmentId, payload) {
  const response = await apiClient.post(`/assignments/${assignmentId}/submit`, payload);
  return response.data?.data;
}

export async function fetchCourseReviews(courseId) {
  const response = await apiClient.get(`/courses/${courseId}/reviews`);
  return response.data?.data;
}

export async function createCourseReview(courseId, payload) {
  const response = await apiClient.post(`/courses/${courseId}/reviews`, payload);
  return response.data?.data;
}

export async function fetchInstructorOverview() {
  const response = await apiClient.get('/instructor/overview');
  return response.data?.data;
}
