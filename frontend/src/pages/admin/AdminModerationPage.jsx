import React, { useEffect, useState } from 'react';
import { AlertCircle } from 'lucide-react';
import {
  assignAdminReport,
  fetchAdminReports,
  resolveAdminReport,
} from '../../services/adminService';

export default function AdminModerationPage() {
  const [reports, setReports] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [resolveTarget, setResolveTarget] = useState(null);
  const [resolutionNotes, setResolutionNotes] = useState('');
  const [actionTaken, setActionTaken] = useState('none');

  const loadReports = async () => {
    setLoading(true);
    try {
      const data = await fetchAdminReports({ status: statusFilter || undefined });
      setReports(data);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load reports.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReports();
  }, [statusFilter]);

  const handleAssign = async (reportId) => {
    try {
      await assignAdminReport(reportId);
      await loadReports();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to assign report.');
    }
  };

  const handleResolve = async (e) => {
    e.preventDefault();
    if (!resolveTarget) return;
    try {
      await resolveAdminReport(resolveTarget.id, {
        status: 'resolved',
        resolution_notes: resolutionNotes,
        action_taken: actionTaken,
      });
      setResolveTarget(null);
      setResolutionNotes('');
      setActionTaken('none');
      await loadReports();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to resolve report.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-[#173F3A]">Content & Safety Moderation</h1>
          <p className="text-sm text-[#242B28]/70">Investigate user and content reports.</p>
        </div>
        <div className="flex gap-2">
          {['', 'pending', 'under_review', 'resolved', 'dismissed'].map((st) => (
            <button
              key={st || 'all'}
              type="button"
              onClick={() => setStatusFilter(st)}
              className={`rounded-full px-3.5 py-1.5 text-xs font-semibold capitalize ${
                statusFilter === st ? 'bg-[#173F3A] text-white' : 'bg-white text-[#242B28]'
              }`}
            >
              {(st || 'All').replace('_', ' ')}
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
        <p className="text-sm text-[#242B28]/65">Loading reports...</p>
      ) : reports.length === 0 ? (
        <div className="rounded-2xl bg-white p-8 text-center text-sm text-[#242B28]/65 shadow-sm">
          No reports found.
        </div>
      ) : (
        <div className="space-y-3">
          {reports.map((r) => (
            <div key={r.id} className="rounded-2xl bg-white p-5 shadow-sm">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <span className="rounded-full bg-[#F5F0E8] px-2.5 py-0.5 text-xs font-semibold uppercase text-[#173F3A]">
                    {r.target_type}
                  </span>
                  <h3 className="mt-2 font-bold text-[#173F3A]">{r.reason}</h3>
                  <p className="text-xs text-[#242B28]/70">Target ID: {r.target_id}</p>
                </div>
                <div className="flex items-center gap-2">
                  <span className="rounded-full bg-[#D9E8C5] px-3 py-1 text-xs font-semibold capitalize text-[#173F3A]">
                    {r.status.replace('_', ' ')}
                  </span>
                  {r.status === 'pending' && (
                    <button
                      type="button"
                      onClick={() => handleAssign(r.id)}
                      className="rounded-xl bg-[#F5F0E8] px-3 py-1.5 text-xs font-semibold text-[#173F3A]"
                    >
                      Assign to Me
                    </button>
                  )}
                  {r.status !== 'resolved' && r.status !== 'dismissed' && (
                    <button
                      type="button"
                      onClick={() => setResolveTarget(r)}
                      className="rounded-xl bg-[#173F3A] px-3 py-1.5 text-xs font-semibold text-white"
                    >
                      Resolve
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {resolveTarget && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
            <h2 className="text-lg font-bold text-[#173F3A]">Resolve Report</h2>
            <form onSubmit={handleResolve} className="mt-4 space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#242B28]">Action Taken</label>
                <select
                  value={actionTaken}
                  onChange={(e) => setActionTaken(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm"
                >
                  <option value="none">No Enforcement Action</option>
                  <option value="remove_content">Remove Content</option>
                  <option value="warn_user">Warn User</option>
                  <option value="restrict_user">Restrict User</option>
                  <option value="suspend_user">Suspend User</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#242B28]">Resolution Notes</label>
                <textarea
                  rows={3}
                  required
                  value={resolutionNotes}
                  onChange={(e) => setResolutionNotes(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm"
                />
              </div>
              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setResolveTarget(null)}
                  className="rounded-xl px-4 py-2 text-sm text-[#242B28]"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-[#173F3A] px-4 py-2 text-sm font-semibold text-white"
                >
                  Save Resolution
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
