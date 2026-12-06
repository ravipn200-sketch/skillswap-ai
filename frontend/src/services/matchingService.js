import apiClient from './apiClient';

export async function fetchMatchingPreferences() {
  const response = await apiClient.get('/matching/preferences');
  return response.data?.data;
}

export async function updateMatchingPreferences(payload) {
  const response = await apiClient.put('/matching/preferences', payload);
  return response.data?.data;
}

export async function discoverDirectMatches() {
  const response = await apiClient.post('/matching/direct/discover');
  return response.data?.data;
}

export async function fetchDirectRecommendations() {
  const response = await apiClient.get('/matching/direct/recommendations');
  return response.data?.data;
}

export async function requestDirectMatch(matchId) {
  const response = await apiClient.post(`/matching/direct/${matchId}/request`);
  return response.data?.data;
}

export async function respondDirectMatch(matchId, decision) {
  const response = await apiClient.post(`/matching/direct/${matchId}/respond`, { decision });
  return response.data?.data;
}

export async function discoverCircularExchanges(payload = { min_cycle_size: 3, max_cycle_size: 4 }) {
  const response = await apiClient.post('/matching/circular/discover', payload);
  return response.data?.data;
}

export async function fetchCircularRecommendations() {
  const response = await apiClient.get('/matching/circular/recommendations');
  return response.data?.data;
}

export async function respondCircularExchange(exchangeId, decision) {
  const response = await apiClient.post(`/matching/circular/${exchangeId}/respond`, { decision });
  return response.data?.data;
}

export async function fetchMyExchanges() {
  const response = await apiClient.get('/matching/my-exchanges');
  return response.data?.data;
}

export async function fetchExchangeDetail(exchangeId) {
  const response = await apiClient.get(`/matching/${exchangeId}`);
  return response.data?.data;
}

export async function cancelOrReportExchange(exchangeId, action, reason = '') {
  const response = await apiClient.post(`/matching/${exchangeId}/cancel`, { action, reason });
  return response.data?.data;
}

export async function fetchExchangeSessions(exchangeId) {
  const response = await apiClient.get(`/exchanges/${exchangeId}/sessions`);
  return response.data?.data;
}

export async function scheduleExchangeSession(exchangeId, payload) {
  const response = await apiClient.post(`/exchanges/${exchangeId}/sessions`, payload);
  return response.data?.data;
}

export async function submitExchangeFeedback(exchangeId, payload) {
  const response = await apiClient.post(`/exchanges/${exchangeId}/feedback`, payload);
  return response.data?.data;
}
