import React, { useEffect, useState } from 'react';
import { ShieldAlert, ExternalLink, AlertCircle } from 'lucide-react';
import {
  fetchAdminCertificates,
  revokeAdminCertificate,
} from '../../services/adminService';
import AdminConfirmationDialog from '../../components/admin/AdminConfirmationDialog';

export default function AdminCertificatesPage() {
  const [certs, setCerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [revokeTarget, setRevokeTarget] = useState(null);

  const loadCerts = async () => {
    setLoading(true);
    try {
      const data = await fetchAdminCertificates();
      setCerts(data);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load certificates.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCerts();
  }, []);

  const handleRevoke = async (reason) => {
    if (!revokeTarget) return;
    try {
      await revokeAdminCertificate(revokeTarget.certificate_id, reason);
      setRevokeTarget(null);
      await loadCerts();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to revoke certificate.');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#173F3A]">Certificate Management</h1>
        <p className="text-sm text-[#242B28]/70">
          Inspect issued certificates, verify records, and revoke compromised credentials.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading certificates...</p>
      ) : certs.length === 0 ? (
        <div className="rounded-2xl bg-white p-8 text-center text-sm text-[#242B28]/65 shadow-sm">
          No certificates issued yet.
        </div>
      ) : (
        <div className="space-y-3">
          {certs.map((c) => (
            <div key={c.certificate_id} className="flex flex-col gap-3 rounded-2xl bg-white p-5 shadow-sm sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="font-mono text-xs font-semibold text-[#173F3A]">{c.certificate_id}</p>
                <h3 className="font-bold text-[#173F3A]">{c.entity_title_snapshot}</h3>
                <p className="text-xs text-[#242B28]/70">
                  Recipient: {c.recipient_name_snapshot} • Type: {c.certificate_type}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span
                  className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                    c.status === 'revoked' ? 'bg-red-50 text-red-700' : 'bg-[#D9E8C5] text-[#173F3A]'
                  }`}
                >
                  {c.status}
                </span>
                <a
                  href={`/verify/${c.verification_code}`}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 rounded-xl bg-[#F5F0E8] px-3 py-1.5 text-xs font-semibold text-[#173F3A]"
                >
                  Verify <ExternalLink className="h-3 w-3" />
                </a>
                {c.status !== 'revoked' && (
                  <button
                    type="button"
                    onClick={() => setRevokeTarget(c)}
                    className="inline-flex items-center gap-1 rounded-xl border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-700"
                  >
                    <ShieldAlert className="h-3.5 w-3.5" />
                    Revoke
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <AdminConfirmationDialog
        isOpen={Boolean(revokeTarget)}
        title="Revoke Certificate"
        description={`Revoke certificate ${revokeTarget?.certificate_id} for ${revokeTarget?.recipient_name_snapshot}.`}
        confirmLabel="Revoke Certificate"
        onConfirm={handleRevoke}
        onClose={() => setRevokeTarget(null)}
      />
    </div>
  );
}
