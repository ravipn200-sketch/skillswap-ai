import apiClient from './apiClient';

export async function fetchDashboardOverview() {
  const response = await apiClient.get('/dashboard/overview');
  return response.data?.data;
}

export async function fetchDashboardActivity() {
  const response = await apiClient.get('/dashboard/activity');
  return response.data?.data;
}

export async function fetchDashboardRecommendations() {
  const response = await apiClient.get('/dashboard/recommendations');
  return response.data?.data;
}
