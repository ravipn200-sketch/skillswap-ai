import React, { useEffect, useState } from 'react';
import { FileText, AlertCircle } from 'lucide-react';
import { fetchAdminAuditLogs } from '../../services/adminService';

export default function AdminAuditLogsPage() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        const data = await fetchAdminAuditLogs({ limit: 150 });
        setLogs(data);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Failed to load audit logs.');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#173F3A]">Administrative Audit Logs</h1>
        <p className="text-sm text-[#242B28]/70">
          Append-only, immutable accountability trail of administrative actions.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading audit logs...</p>
      ) : logs.length === 0 ? (
        <div className="rounded-2xl bg-white p-10 text-center shadow-sm">
          <FileText className="mx-auto h-8 w-8 text-[#173F3A]/40" />
          <p className="mt-2 text-sm text-[#242B28]/65">No audit records yet.</p>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-2xl bg-white shadow-sm">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-[#F5F0E8] bg-[#F5F0E8]/50 font-semibold uppercase text-[#242B28]/70">
              <tr>
                <th className="px-4 py-3">Audit ID</th>
                <th className="px-4 py-3">Action</th>
                <th className="px-4 py-3">Actor Role</th>
                <th className="px-4 py-3">Entity</th>
                <th className="px-4 py-3">Reason</th>
                <th className="px-4 py-3">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#F5F0E8]">
              {logs.map((log) => (
                <tr key={log.audit_id}>
                  <td className="px-4 py-3 font-mono text-[#173F3A]">{log.audit_id}</td>
                  <td className="px-4 py-3 font-semibold">{log.action}</td>
                  <td className="px-4 py-3 capitalize">{log.actor_role}</td>
                  <td className="px-4 py-3">
                    {log.entity_type}: {log.entity_id}
                  </td>
                  <td className="px-4 py-3 text-[#242B28]/75">{log.reason || '—'}</td>
                  <td className="px-4 py-3 text-[#242B28]/60">
                    {log.timestamp ? new Date(log.timestamp).toLocaleString() : ''}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
