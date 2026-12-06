import React, { useEffect, useState } from 'react';
import { CheckCircle2, XCircle, AlertCircle } from 'lucide-react';
import {
  approveAdminSkill,
  fetchAdminSkills,
  rejectAdminSkill,
} from '../../services/adminService';
import AdminConfirmationDialog from '../../components/admin/AdminConfirmationDialog';

export default function AdminSkillsPage() {
  const [skills, setSkills] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [rejectTarget, setRejectTarget] = useState(null);

  const loadSkills = async () => {
    setLoading(true);
    try {
      const data = await fetchAdminSkills({ status: statusFilter || undefined });
      setSkills(data);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load skills.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSkills();
  }, [statusFilter]);

  const handleApprove = async (skillId) => {
    try {
      await approveAdminSkill(skillId, { verified: true });
      await loadSkills();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to approve skill.');
    }
  };

  const handleReject = async (reason) => {
    if (!rejectTarget) return;
    try {
      await rejectAdminSkill(rejectTarget.id, reason);
      setRejectTarget(null);
      await loadSkills();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to reject skill.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-[#173F3A]">Skill Moderation</h1>
          <p className="text-sm text-[#242B28]/70">
            Review custom skill submissions and verify catalog entries.
          </p>
        </div>
        <div className="flex gap-2">
          {['', 'pending', 'approved', 'rejected'].map((st) => (
            <button
              key={st || 'all'}
              type="button"
              onClick={() => setStatusFilter(st)}
              className={`rounded-full px-3.5 py-1.5 text-xs font-semibold capitalize ${
                statusFilter === st ? 'bg-[#173F3A] text-white' : 'bg-white text-[#242B28]'
              }`}
            >
              {st || 'All'}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading skills...</p>
      ) : skills.length === 0 ? (
        <div className="rounded-2xl bg-white p-8 text-center text-sm text-[#242B28]/65 shadow-sm">
          No skills match the selected filter.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {skills.map((sk) => (
            <div key={sk.id} className="rounded-2xl bg-white p-5 shadow-sm">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h3 className="font-bold text-[#173F3A]">{sk.name}</h3>
                  <p className="text-xs text-[#242B28]/65">{sk.category}</p>
                </div>
                <span className="rounded-full bg-[#F5F0E8] px-2.5 py-0.5 text-xs font-semibold capitalize text-[#173F3A]">
                  {sk.moderation_status}
                </span>
              </div>
              {sk.description && (
                <p className="mt-2 text-xs text-[#242B28]/80">{sk.description}</p>
              )}
              <div className="mt-4 flex gap-2">
                {sk.moderation_status !== 'approved' && (
                  <button
                    type="button"
                    onClick={() => handleApprove(sk.id)}
                    className="inline-flex items-center gap-1 rounded-xl bg-[#D9E8C5] px-3 py-1.5 text-xs font-semibold text-[#173F3A]"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Approve
                  </button>
                )}
                {sk.moderation_status !== 'rejected' && (
                  <button
                    type="button"
                    onClick={() => setRejectTarget(sk)}
                    className="inline-flex items-center gap-1 rounded-xl border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-700"
                  >
                    <XCircle className="h-3.5 w-3.5" />
                    Reject
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <AdminConfirmationDialog
        isOpen={Boolean(rejectTarget)}
        title="Reject Custom Skill"
        description={`Provide a rejection reason for "${rejectTarget?.name}".`}
        confirmLabel="Reject Skill"
        onConfirm={handleReject}
        onClose={() => setRejectTarget(null)}
      />
    </div>
  );
}
