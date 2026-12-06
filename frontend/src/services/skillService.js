import apiClient from './apiClient';

export async function fetchSkills(params = {}) {
  const response = await apiClient.get('/skills', { params });
  return response.data?.data;
}

export async function searchSkills(params = {}) {
  const response = await apiClient.get('/skills/search', { params });
  return response.data?.data;
}

export async function fetchSkillCategories() {
  const response = await apiClient.get('/skills/categories');
  return response.data?.data;
}

export async function fetchSkillDetails(skillId) {
  const response = await apiClient.get(`/skills/${skillId}`);
  return response.data?.data;
}

export async function fetchRelatedSkills(skillId, limit = 4) {
  const response = await apiClient.get(`/skills/${skillId}/related`, { params: { limit } });
  return response.data?.data;
}

export async function submitCustomSkill(payload) {
  const response = await apiClient.post('/skills/custom', payload);
  return response.data?.data;
}

export async function fetchSavedSkills() {
  const response = await apiClient.get('/skills/saved');
  return response.data?.data;
}

export async function saveSkill(skillId) {
  const response = await apiClient.post(`/skills/${skillId}/save`);
  return response.data?.data;
}

export async function unsaveSkill(skillId) {
  const response = await apiClient.delete(`/skills/${skillId}/save`);
  return response.data;
}

export async function addSkillToLearning(skillId, payload = {}) {
  const response = await apiClient.post(`/skills/${skillId}/add-to-learning`, payload);
  return response.data?.data;
}

export async function addSkillToTeaching(skillId, payload = {}) {
  const response = await apiClient.post(`/skills/${skillId}/add-to-teaching`, payload);
  return response.data?.data;
}
