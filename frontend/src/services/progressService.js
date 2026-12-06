import apiClient from './apiClient';

export async function fetchProgressOverview() {
  const res = await apiClient.get('/progress/overview');
  return res.data?.data;
}

export async function fetchLearningActivity(params = {}) {
  const res = await apiClient.get('/progress/activity', { params });
  return res.data?.data || [];
}

export async function fetchCourseProgress() {
  const res = await apiClient.get('/progress/courses');
  return res.data?.data || [];
}

export async function fetchSkillProgress() {
  const res = await apiClient.get('/progress/skills');
  return res.data?.data || [];
}

export async function updateSkillProficiency(payload) {
  const res = await apiClient.put('/progress/skills', payload);
  return res.data?.data;
}

export async function fetchLearningAnalytics() {
  const res = await apiClient.get('/progress/analytics');
  return res.data?.data;
}
