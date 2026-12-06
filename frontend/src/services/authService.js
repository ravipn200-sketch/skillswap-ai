import apiClient from './apiClient';

export async function registerAccount(payload) {
  const response = await apiClient.post('/auth/register', payload);
  return response.data?.data;
}

export async function loginAccount(payload) {
  const response = await apiClient.post('/auth/login', payload);
  return response.data?.data;
}

export async function fetchCurrentUser() {
  const response = await apiClient.get('/auth/me');
  return response.data?.data;
}

export async function logoutAccount() {
  const response = await apiClient.post('/auth/logout');
  return response.data;
}

export async function forgotPassword(payload) {
  const response = await apiClient.post('/auth/forgot-password', payload);
  return response.data;
}

export async function resetPassword(payload) {
  const response = await apiClient.post('/auth/reset-password', payload);
  return response.data;
}
