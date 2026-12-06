import React, { useEffect, useState } from 'react';
import { Link, useOutletContext, useParams } from 'react-router-dom';
import { ArrowLeft, AlertCircle } from 'lucide-react';
import { changeAdminUserRole, fetchAdminUserDetail } from '../../services/adminService';

export default function AdminUserDetailsPage() {
  const { userId } = useParams();
  const { permissions = [] } = useOutletContext() || {};
  const canChangeRole = permissions.includes('users.role_change');

  const [detail, setDetail] = useState(null);
  const [newRole, setNewRole] = useState('');
  const [reason, setReason] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const data = await fetchAdminUserDetail(userId);
      setDetail(data);
      setNewRole(data?.user?.role || 'learner');
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load user details.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [userId]);

  const handleRoleUpdate = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    try {
      await changeAdminUserRole(userId, newRole, reason);
      setReason('');
      await load();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to change role.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <p className="text-sm text-[#242B28]/70">Loading user details...</p>;

  const u = detail?.user;

  return (
    <div className="space-y-6">
      <Link
        to="/admin/users"
        className="inline-flex items-center gap-1 text-xs font-semibold text-[#173F3A] hover:underline"
      >
        <ArrowLeft className="h-3.5 w-3.5" />
        Back to Users
      </Link>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {u && (
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="rounded-2xl bg-white p-6 shadow-sm space-y-3">
            <h1 className="text-xl font-bold text-[#173F3A]">{u.full_name}</h1>
            <p className="text-sm text-[#242B28]/75">{u.email}</p>
            <div className="flex gap-2 pt-2 text-xs">
              <span className="rounded-full bg-[#D9E8C5] px-3 py-1 font-semibold capitalize text-[#173F3A]">
                Role: {u.role}
              </span>
              <span className="rounded-full bg-[#F5F0E8] px-3 py-1 font-semibold capitalize text-[#242B28]">
                Status: {u.account_status}
              </span>
            </div>
            <div className="border-t border-[#F5F0E8] pt-4 text-xs text-[#242B28]/75 space-y-1">
              <p>Country: {detail?.profile?.country || 'Not specified'}</p>
              <p>Enrollments: {detail?.enrollment_summary?.total ?? 0} ({detail?.enrollment_summary?.completed ?? 0} completed)</p>
              <p>Community Memberships: {detail?.community_memberships_count ?? 0}</p>
            </div>
          </div>

          {canChangeRole && (
            <div className="rounded-2xl bg-white p-6 shadow-sm">
              <h2 className="text-base font-bold text-[#173F3A]">Role Assignment (Super Admin)</h2>
              <form onSubmit={handleRoleUpdate} className="mt-4 space-y-3">
                <select
                  value={newRole}
                  onChange={(e) => setNewRole(e.target.value)}
                  className="w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm"
                >
                  <option value="learner">Learner</option>
                  <option value="student">Student</option>
                  <option value="instructor">Instructor</option>
                  <option value="moderator">Moderator</option>
                  <option value="admin">Admin</option>
                  <option value="super_admin">Super Admin</option>
                </select>
                <input
                  type="text"
                  required
                  minLength={5}
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  placeholder="Reason for role change..."
                  className="w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm"
                />
                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-xl bg-[#173F3A] px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
                >
                  {saving ? 'Updating...' : 'Update Role'}
                </button>
              </form>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
