import React, { useEffect, useState } from 'react';
import { Link, useOutletContext } from 'react-router-dom';
import { Search, ShieldBan, RotateCcw, Eye, AlertCircle } from 'lucide-react';
import {
  fetchAdminUsers,
  restoreAdminUser,
  suspendAdminUser,
} from '../../services/adminService';
import AdminConfirmationDialog from '../../components/admin/AdminConfirmationDialog';

export default function AdminUsersPage() {
  const { permissions = [] } = useOutletContext() || {};
  const permSet = new Set(permissions);

  const [users, setUsers] = useState([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState('');
  const [role, setRole] = useState('');
  const [accountStatus, setAccountStatus] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [dialog, setDialog] = useState(null);
  const [acting, setActing] = useState(false);

  const loadUsers = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchAdminUsers({
        search: search || undefined,
        role: role || undefined,
        account_status: accountStatus || undefined,
        limit: 50,
      });
      setUsers(data?.items || []);
      setTotal(data?.total || 0);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load users.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, [role, accountStatus]);

  const handleConfirm = async (reason) => {
    if (!dialog) return;
    setActing(true);
    setError('');
    try {
      if (dialog.type === 'suspend') {
        await suspendAdminUser(dialog.user.id, reason);
      } else if (dialog.type === 'restore') {
        await restoreAdminUser(dialog.user.id, reason);
      }
      setDialog(null);
      await loadUsers();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Action failed.');
    } finally {
      setActing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-[#173F3A]">User Management</h1>
          <p className="text-sm text-[#242B28]/70">Total matching accounts: {total}</p>
        </div>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="flex flex-wrap items-center gap-3 rounded-2xl bg-white p-4 shadow-sm">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-[#242B28]/45" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && loadUsers()}
            placeholder="Search by name or email..."
            className="w-full rounded-xl border border-[#242B28]/15 pl-9 pr-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
          />
        </div>
        <select
          value={role}
          onChange={(e) => setRole(e.target.value)}
          className="rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm"
        >
          <option value="">All Roles</option>
          <option value="learner">Learner</option>
          <option value="student">Student</option>
          <option value="instructor">Instructor</option>
          <option value="moderator">Moderator</option>
          <option value="admin">Admin</option>
          <option value="super_admin">Super Admin</option>
        </select>
        <select
          value={accountStatus}
          onChange={(e) => setAccountStatus(e.target.value)}
          className="rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm"
        >
          <option value="">All Statuses</option>
          <option value="active">Active</option>
          <option value="suspended">Suspended</option>
          <option value="restricted">Restricted</option>
        </select>
        <button
          type="button"
          onClick={loadUsers}
          className="rounded-xl bg-[#173F3A] px-4 py-2 text-sm font-semibold text-white"
        >
          Search
        </button>
      </div>

      <div className="overflow-x-auto rounded-2xl bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-[#F5F0E8] bg-[#F5F0E8]/50 text-xs font-semibold uppercase text-[#242B28]/70">
            <tr>
              <th className="px-5 py-3">User</th>
              <th className="px-5 py-3">Role</th>
              <th className="px-5 py-3">Status</th>
              <th className="px-5 py-3">Joined</th>
              <th className="px-5 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#F5F0E8]">
            {loading ? (
              <tr>
                <td colSpan={5} className="px-5 py-8 text-center text-[#242B28]/60">
                  Loading users...
                </td>
              </tr>
            ) : users.length === 0 ? (
              <tr>
                <td colSpan={5} className="px-5 py-8 text-center text-[#242B28]/60">
                  No users found.
                </td>
              </tr>
            ) : (
              users.map((u) => (
                <tr key={u.id} className="hover:bg-[#F5F0E8]/30">
                  <td className="px-5 py-3">
                    <p className="font-semibold text-[#173F3A]">{u.full_name}</p>
                    <p className="text-xs text-[#242B28]/65">{u.email}</p>
                  </td>
                  <td className="px-5 py-3 capitalize">{u.role}</td>
                  <td className="px-5 py-3">
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${
                        u.account_status === 'suspended'
                          ? 'bg-red-50 text-red-700'
                          : 'bg-[#D9E8C5] text-[#173F3A]'
                      }`}
                    >
                      {u.account_status || 'active'}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-xs text-[#242B28]/65">
                    {u.created_at ? new Date(u.created_at).toLocaleDateString() : 'N/A'}
                  </td>
                  <td className="px-5 py-3">
                    <div className="flex justify-end gap-2">
                      <Link
                        to={`/admin/users/${u.id}`}
                        className="inline-flex items-center gap-1 rounded-lg bg-[#F5F0E8] px-2.5 py-1.5 text-xs font-semibold text-[#173F3A]"
                      >
                        <Eye className="h-3.5 w-3.5" />
                        View
                      </Link>
                      {u.account_status !== 'suspended' && permSet.has('users.suspend') && (
                        <button
                          type="button"
                          onClick={() => setDialog({ type: 'suspend', user: u })}
                          className="inline-flex items-center gap-1 rounded-lg border border-red-200 px-2.5 py-1.5 text-xs font-semibold text-red-700 hover:bg-red-50"
                        >
                          <ShieldBan className="h-3.5 w-3.5" />
                          Suspend
                        </button>
                      )}
                      {u.account_status === 'suspended' && permSet.has('users.restore') && (
                        <button
                          type="button"
                          onClick={() => setDialog({ type: 'restore', user: u })}
                          className="inline-flex items-center gap-1 rounded-lg bg-[#D9E8C5] px-2.5 py-1.5 text-xs font-semibold text-[#173F3A]"
                        >
                          <RotateCcw className="h-3.5 w-3.5" />
                          Restore
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      <AdminConfirmationDialog
        isOpen={Boolean(dialog)}
        title={dialog?.type === 'suspend' ? 'Suspend User Account' : 'Restore User Account'}
        description={`Confirm ${dialog?.type} for ${dialog?.user?.full_name} (${dialog?.user?.email}).`}
        confirmLabel={dialog?.type === 'suspend' ? 'Suspend Account' : 'Restore Account'}
        onConfirm={handleConfirm}
        onClose={() => setDialog(null)}
        loading={acting}
      />
    </div>
  );
}
