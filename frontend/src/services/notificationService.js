import apiClient from './apiClient';

export async function fetchNotifications(params = {}) {
  const response = await apiClient.get('/notifications', { params });
  return response.data?.data;
}

export async function markNotificationRead(notificationId) {
  const response = await apiClient.post(`/notifications/${notificationId}/read`);
  return response.data?.data;
}

export async function markAllNotificationsRead() {
  const response = await apiClient.post('/notifications/read-all');
  return response.data?.data;
}

export async function deleteNotification(notificationId) {
  const response = await apiClient.delete(`/notifications/${notificationId}`);
  return response.data;
}
