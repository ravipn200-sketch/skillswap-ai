import apiClient from './apiClient';

export async function fetchProfile() {
  const response = await apiClient.get('/profile');
  return response.data?.data;
}

export async function saveProfileProgress(payload) {
  const response = await apiClient.put('/profile', payload);
  return response.data?.data;
}

export async function completeOnboarding(payload) {
  const response = await apiClient.put('/profile/onboarding', payload);
  return response.data?.data;
}

export async function fetchOnboardingStatus() {
  const response = await apiClient.get('/profile/onboarding-status');
  return response.data?.data;
}
