import React, { useEffect, useState } from 'react';
import { AlertCircle } from 'lucide-react';
import { fetchAdminExchanges } from '../../services/adminService';

export default function AdminExchangesPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        const res = await fetchAdminExchanges();
        setData(res);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Failed to load skill exchange oversight.');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#173F3A]">Skill Exchange Oversight</h1>
        <p className="text-sm text-[#242B28]/70">
          Direct reciprocal matches, circular exchange groups, and exchange sessions.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading exchanges...</p>
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Direct Matches</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.direct_matches_count ?? 0}</p>
            </div>
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Circular Groups</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.circular_groups_count ?? 0}</p>
            </div>
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Exchange Sessions</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.sessions_count ?? 0}</p>
            </div>
          </div>

          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <h2 className="text-base font-bold text-[#173F3A]">Exchange Sessions</h2>
            {!(data?.sessions?.length) ? (
              <p className="mt-4 text-sm text-[#242B28]/60">No exchange sessions recorded.</p>
            ) : (
              <div className="mt-4 space-y-2 text-xs">
                {data.sessions.map((s) => (
                  <div key={s.id} className="flex justify-between rounded-xl bg-[#F5F0E8]/60 px-4 py-2.5">
                    <span>{s.exchange_type} exchange • {(s.participant_ids || []).length} participants</span>
                    <span className="font-semibold capitalize text-[#173F3A]">{s.status}</span>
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
