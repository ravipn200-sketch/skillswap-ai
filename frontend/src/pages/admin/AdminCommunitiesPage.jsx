import React, { useEffect, useState } from 'react';
import { AlertCircle } from 'lucide-react';
import {
  fetchAdminCommunities,
  updateAdminCommunityStatus,
} from '../../services/adminService';
import AdminConfirmationDialog from '../../components/admin/AdminConfirmationDialog';

export default function AdminCommunitiesPage() {
  const [communities, setCommunities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [target, setTarget] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const data = await fetchAdminCommunities();
      setCommunities(data);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load communities.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleConfirm = async (reason) => {
    if (!target) return;
    try {
      await updateAdminCommunityStatus(target.community.id, target.nextStatus, reason);
      setTarget(null);
      await load();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to update community.');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#173F3A]">Community Management</h1>
        <p className="text-sm text-[#242B28]/70">Monitor communities, membership counts, and status.</p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading communities...</p>
      ) : communities.length === 0 ? (
        <div className="rounded-2xl bg-white p-8 text-center text-sm text-[#242B28]/65 shadow-sm">
          No communities found.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {communities.map((c) => (
            <div key={c.id} className="rounded-2xl bg-white p-5 shadow-sm">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-bold text-[#173F3A]">{c.name}</h3>
                  <p className="text-xs text-[#242B28]/65">
                    {c.category} • {c.visibility} • {c.member_count} members
                  </p>
                </div>
                <span className="rounded-full bg-[#F5F0E8] px-2.5 py-0.5 text-xs font-semibold capitalize text-[#173F3A]">
                  {c.status}
                </span>
              </div>
              <div className="mt-4 flex gap-2">
                {c.status === 'active' ? (
                  <button
                    type="button"
                    onClick={() => setTarget({ community: c, nextStatus: 'suspended' })}
                    className="rounded-xl border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-700"
                  >
                    Suspend
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() => setTarget({ community: c, nextStatus: 'active' })}
                    className="rounded-xl bg-[#D9E8C5] px-3 py-1.5 text-xs font-semibold text-[#173F3A]"
                  >
                    Restore
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <AdminConfirmationDialog
        isOpen={Boolean(target)}
        title={`Set Community to ${target?.nextStatus}`}
        description={`Confirm updating "${target?.community?.name}" status to ${target?.nextStatus}.`}
        confirmLabel="Confirm"
        onConfirm={handleConfirm}
        onClose={() => setTarget(null)}
      />
    </div>
  );
}
