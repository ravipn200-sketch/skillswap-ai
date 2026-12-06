import apiClient from './apiClient';

export async function fetchConversations() {
  const response = await apiClient.get('/messages/conversations');
  return response.data?.data;
}

export async function startConversation(recipientId) {
  const response = await apiClient.post('/messages/conversations', { recipient_id: recipientId });
  return response.data?.data;
}

export async function fetchConversationMessages(conversationId) {
  const response = await apiClient.get(`/messages/conversations/${conversationId}`);
  return response.data?.data;
}

export async function sendPrivateMessage(conversationId, content) {
  const response = await apiClient.post(`/messages/conversations/${conversationId}/messages`, { content });
  return response.data?.data;
}

export async function blockUser(userId) {
  const response = await apiClient.post(`/users/${userId}/block`);
  return response.data;
}

export async function submitReport(payload) {
  const response = await apiClient.post('/reports', payload);
  return response.data?.data;
}
