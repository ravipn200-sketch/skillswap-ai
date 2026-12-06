import apiClient from './apiClient';

export async function fetchMentors(params = {}) {
  const response = await apiClient.get('/mentorship/mentors', { params });
  return response.data?.data;
}

export async function fetchMyMentorProfile() {
  const response = await apiClient.get('/mentorship/profile');
  return response.data?.data;
}

export async function updateMyMentorProfile(payload) {
  const response = await apiClient.put('/mentorship/profile', payload);
  return response.data?.data;
}

export async function sendMentorshipRequest(payload) {
  const response = await apiClient.post('/mentorship/requests', payload);
  return response.data?.data;
}

export async function fetchMentorshipRequests() {
  const response = await apiClient.get('/mentorship/requests');
  return response.data?.data;
}

export async function respondMentorshipRequest(requestId, decision) {
  const response = await apiClient.post(`/mentorship/requests/${requestId}/respond`, { decision });
  return response.data?.data;
}

export async function fetchMentorshipRelationships() {
  const response = await apiClient.get('/mentorship/relationships');
  return response.data?.data;
}

export async function fetchLearningSessions() {
  const response = await apiClient.get('/sessions');
  return response.data?.data;
}

export async function createLearningSession(payload) {
  const response = await apiClient.post('/sessions', payload);
  return response.data?.data;
}

export async function cancelLearningSession(sessionId) {
  const response = await apiClient.post(`/sessions/${sessionId}/cancel`);
  return response.data?.data;
}
