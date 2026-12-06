import apiClient from './apiClient';

export async function fetchAdminSession() {
  const res = await apiClient.get('/admin/me');
  return res.data?.data;
}

export async function fetchAdminOverview() {
  const res = await apiClient.get('/admin/overview');
  return res.data?.data;
}

export async function fetchAdminAnalytics() {
  const res = await apiClient.get('/admin/analytics');
  return res.data?.data;
}

export async function fetchAdminUsers(params = {}) {
  const res = await apiClient.get('/admin/users', { params });
  return res.data?.data;
}

export async function fetchAdminUserDetail(userId) {
  const res = await apiClient.get(`/admin/users/${userId}`);
  return res.data?.data;
}

export async function suspendAdminUser(userId, reason) {
  const res = await apiClient.post(`/admin/users/${userId}/suspend`, { reason });
  return res.data?.data;
}

export async function restoreAdminUser(userId, reason) {
  const res = await apiClient.post(`/admin/users/${userId}/restore`, { reason });
  return res.data?.data;
}

export async function changeAdminUserRole(userId, role, reason) {
  const res = await apiClient.patch(`/admin/users/${userId}/role`, { role, reason });
  return res.data?.data;
}

export async function fetchAdminSkills(params = {}) {
  const res = await apiClient.get('/admin/skills', { params });
  return res.data?.data || [];
}

export async function approveAdminSkill(skillId, payload = {}) {
  const res = await apiClient.post(`/admin/skills/${skillId}/approve`, payload);
  return res.data?.data;
}

export async function rejectAdminSkill(skillId, reason) {
  const res = await apiClient.post(`/admin/skills/${skillId}/reject`, { reason });
  return res.data?.data;
}

export async function fetchAdminCourses(params = {}) {
  const res = await apiClient.get('/admin/courses', { params });
  return res.data?.data || [];
}

export async function approveAdminCourse(courseId, reason = 'Approved and published') {
  const res = await apiClient.post(`/admin/courses/${courseId}/approve`, { reason });
  return res.data?.data;
}

export async function rejectAdminCourse(courseId, reason, status_target = 'rejected') {
  const res = await apiClient.post(`/admin/courses/${courseId}/reject`, {
    reason,
    status_target,
  });
  return res.data?.data;
}

export async function fetchAdminReports(params = {}) {
  const res = await apiClient.get('/admin/reports', { params });
  return res.data?.data || [];
}

export async function assignAdminReport(reportId, moderator_id = null) {
  const res = await apiClient.post(`/admin/reports/${reportId}/assign`, { moderator_id });
  return res.data?.data;
}

export async function resolveAdminReport(reportId, payload) {
  const res = await apiClient.post(`/admin/reports/${reportId}/resolve`, payload);
  return res.data?.data;
}

export async function fetchAdminCommunities(params = {}) {
  const res = await apiClient.get('/admin/communities', { params });
  return res.data?.data || [];
}

export async function updateAdminCommunityStatus(communityId, status, reason) {
  const res = await apiClient.post(`/admin/communities/${communityId}/status`, {
    status,
    reason,
  });
  return res.data?.data;
}

export async function fetchAdminMentorship() {
  const res = await apiClient.get('/admin/mentorship');
  return res.data?.data;
}

export async function fetchAdminExchanges() {
  const res = await apiClient.get('/admin/exchanges');
  return res.data?.data;
}

export async function fetchAdminCertificates() {
  const res = await apiClient.get('/admin/certificates');
  return res.data?.data || [];
}

export async function revokeAdminCertificate(certificateId, reason) {
  const res = await apiClient.post(`/admin/certificates/${certificateId}/revoke`, { reason });
  return res.data?.data;
}

export async function fetchAdminAIUsage() {
  const res = await apiClient.get('/admin/ai-usage');
  return res.data?.data;
}

export async function updateAdminAILimit(daily_message_limit) {
  const res = await apiClient.patch('/admin/ai-usage/config', { daily_message_limit });
  return res.data?.data;
}

export async function fetchAdminAuditLogs(params = {}) {
  const res = await apiClient.get('/admin/audit-logs', { params });
  return res.data?.data || [];
}
