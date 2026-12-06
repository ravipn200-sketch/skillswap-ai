import apiClient from './apiClient';

export async function fetchCommunities(params = {}) {
  const response = await apiClient.get('/communities', { params });
  return response.data?.data;
}

export async function createCommunity(payload) {
  const response = await apiClient.post('/communities', payload);
  return response.data?.data;
}

export async function fetchCommunityDetail(communityId) {
  const response = await apiClient.get(`/communities/${communityId}`);
  return response.data?.data;
}

export async function joinCommunity(communityId) {
  const response = await apiClient.post(`/communities/${communityId}/join`);
  return response.data?.data;
}

export async function leaveCommunity(communityId) {
  const response = await apiClient.post(`/communities/${communityId}/leave`);
  return response.data;
}

export async function fetchCommunityPosts(communityId, params = {}) {
  const response = await apiClient.get(`/communities/${communityId}/posts`, { params });
  return response.data?.data;
}

export async function createCommunityPost(communityId, payload) {
  const response = await apiClient.post(`/communities/${communityId}/posts`, payload);
  return response.data?.data;
}

export async function updateCommunityPost(postId, payload) {
  const response = await apiClient.put(`/posts/${postId}`, payload);
  return response.data?.data;
}

export async function deleteCommunityPost(postId) {
  const response = await apiClient.delete(`/posts/${postId}`);
  return response.data;
}

export async function addPostComment(postId, payload) {
  const response = await apiClient.post(`/posts/${postId}/comments`, payload);
  return response.data?.data;
}

export async function togglePostReaction(postId, reactionType = 'like') {
  const response = await apiClient.post(`/posts/${postId}/reactions`, { reaction_type: reactionType });
  return response.data?.data;
}
