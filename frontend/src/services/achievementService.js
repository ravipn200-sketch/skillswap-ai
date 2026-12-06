import apiClient from './apiClient';

export async function fetchAchievementCatalog() {
  const res = await apiClient.get('/achievements');
  return res.data?.data || [];
}

export async function fetchMyAchievements() {
  const res = await apiClient.get('/achievements/mine');
  return res.data?.data;
}
