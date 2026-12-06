import React, { useEffect, useState } from 'react';
import { AlertCircle } from 'lucide-react';
import { fetchAdminMentorship } from '../../services/adminService';

export default function AdminMentorshipPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        const res = await fetchAdminMentorship();
        setData(res);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Failed to load mentorship oversight.');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#173F3A]">Mentorship Oversight</h1>
        <p className="text-sm text-[#242B28]/70">
          Read-only oversight of mentorship requests, relationships, and sessions.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading mentorship records...</p>
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Total Requests</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.requests_count ?? 0}</p>
            </div>
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Relationships</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.relationships_count ?? 0}</p>
            </div>
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Learning Sessions</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.sessions_count ?? 0}</p>
            </div>
          </div>

          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <h2 className="text-base font-bold text-[#173F3A]">Mentorship Relationships</h2>
            {!(data?.relationships?.length) ? (
              <p className="mt-4 text-sm text-[#242B28]/60">No mentorship relationships recorded.</p>
            ) : (
              <div className="mt-4 space-y-2 text-xs">
                {data.relationships.map((r) => (
                  <div key={r.id} className="flex justify-between rounded-xl bg-[#F5F0E8]/60 px-4 py-2.5">
                    <span>Mentor: {r.mentor_id} • Learner: {r.learner_id}</span>
                    <span className="font-semibold capitalize text-[#173F3A]">{r.status}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
