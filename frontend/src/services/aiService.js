import apiClient from './apiClient';

export async function fetchAIStatus() {
  const response = await apiClient.get('/ai/status');
  return response.data?.data;
}

export async function fetchConversations(params = {}) {
  const response = await apiClient.get('/ai/conversations', { params });
  return response.data?.data;
}

export async function createConversation(payload) {
  const response = await apiClient.post('/ai/conversations', payload);
  return response.data?.data;
}

export async function renameConversation(conversationId, title) {
  const response = await apiClient.patch(`/ai/conversations/${conversationId}`, { title });
  return response.data?.data;
}

export async function deleteConversation(conversationId) {
  const response = await apiClient.delete(`/ai/conversations/${conversationId}`);
  return response.data;
}

export async function fetchMessages(conversationId, params = {}) {
  const response = await apiClient.get(`/ai/conversations/${conversationId}/messages`, { params });
  return response.data?.data;
}

export async function sendTutorMessage(conversationId, payload) {
  const response = await apiClient.post(`/ai/conversations/${conversationId}/messages`, payload);
  return response.data?.data;
}

export async function generateRoadmapProposal(payload) {
  const response = await apiClient.post('/ai/roadmap/generate', payload);
  return response.data?.data;
}

export async function saveRoadmap(payload) {
  const response = await apiClient.post('/roadmaps', payload);
  return response.data?.data;
}

export async function fetchRoadmaps() {
  const response = await apiClient.get('/roadmaps');
  return response.data?.data;
}

export async function fetchRoadmapDetail(roadmapId) {
  const response = await apiClient.get(`/roadmaps/${roadmapId}`);
  return response.data?.data;
}

export async function updateRoadmap(roadmapId, payload) {
  const response = await apiClient.put(`/roadmaps/${roadmapId}`, payload);
  return response.data?.data;
}

export async function generateAIQuiz(payload) {
  const response = await apiClient.post('/ai/quiz/generate', payload);
  return response.data?.data;
}

export async function submitAIQuiz(quizId, answers) {
  const response = await apiClient.post(`/ai/quiz/${quizId}/submit`, { answers });
  return response.data?.data;
}

export async function fetchAIQuizAttempts() {
  const response = await apiClient.get('/ai/quiz/attempts');
  return response.data?.data;
}
