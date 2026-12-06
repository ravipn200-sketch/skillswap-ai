import React, { useEffect, useState } from 'react';
import { Award, Plus, AlertCircle, CheckCircle2 } from 'lucide-react';
import {
  downloadCertificatePdf,
  fetchMyCertificates,
  issueCertificate,
} from '../services/certificateService';
import CertificateCard from '../components/certificates/CertificateCard';
import CertificatePreview from '../components/certificates/CertificatePreview';

export default function CertificatePage() {
  const [certificates, setCertificates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');
  const [previewCert, setPreviewCert] = useState(null);
  const [downloadingId, setDownloadingId] = useState(null);
  const [showClaimModal, setShowClaimModal] = useState(false);
  const [claimForm, setClaimForm] = useState({
    certificate_type: 'course_completion',
    entity_id: '',
  });
  const [claiming, setClaiming] = useState(false);

  const loadCertificates = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchMyCertificates();
      setCertificates(data);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load certificates.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCertificates();
  }, []);

  const handleDownload = async (certificateId) => {
    setDownloadingId(certificateId);
    setError('');
    try {
      await downloadCertificatePdf(certificateId);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to download certificate PDF.');
    } finally {
      setDownloadingId(null);
    }
  };

  const handleCopyLink = async (verificationCode) => {
    const url = `${window.location.origin}/verify/${verificationCode}`;
    try {
      await navigator.clipboard.writeText(url);
      setToast('Verification link copied to clipboard.');
      setTimeout(() => setToast(''), 3000);
    } catch {
      setToast(url);
    }
  };

  const handleClaim = async (e) => {
    e.preventDefault();
    setClaiming(true);
    setError('');
    try {
      await issueCertificate(claimForm);
      setShowClaimModal(false);
      setClaimForm({ certificate_type: 'course_completion', entity_id: '' });
      await loadCertificates();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Not eligible for this certificate yet.');
    } finally {
      setClaiming(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F5F0E8] px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-6xl space-y-6">
        <div className="flex flex-col gap-4 rounded-2xl bg-white p-6 shadow-sm sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-[#173F3A]">Digital Certificates</h1>
            <p className="mt-1 text-sm text-[#242B28]/70">
              Platform-issued completion certificates with verifiable QR codes and downloadable PDFs.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setShowClaimModal(true)}
            className="inline-flex items-center gap-2 rounded-xl bg-[#173F3A] px-4 py-2.5 text-sm font-semibold text-white hover:bg-[#173F3A]/90"
          >
            <Plus className="h-4 w-4" />
            Claim Eligible Certificate
          </button>
        </div>

        {toast && (
          <div className="flex items-center gap-2 rounded-xl bg-[#D9E8C5] px-4 py-3 text-sm font-medium text-[#173F3A]">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>{toast}</span>
          </div>
        )}

        {error && (
          <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {loading ? (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-56 animate-pulse rounded-2xl bg-white/70" />
            ))}
          </div>
        ) : certificates.length === 0 ? (
          <div className="rounded-2xl bg-white p-12 text-center shadow-sm">
            <Award className="mx-auto h-10 w-10 text-[#173F3A]/40" />
            <h2 className="mt-3 text-lg font-semibold text-[#173F3A]">
              No certificates issued yet
            </h2>
            <p className="mt-1 text-sm text-[#242B28]/70">
              Complete all lessons and required assessments in a course, roadmap, exchange, or mentorship program to earn a certificate.
            </p>
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {certificates.map((cert) => (
              <CertificateCard
                key={cert.certificate_id}
                certificate={cert}
                onPreview={setPreviewCert}
                onDownload={handleDownload}
                onCopyLink={handleCopyLink}
                downloading={downloadingId === cert.certificate_id}
              />
            ))}
          </div>
        )}
      </div>

      {previewCert && (
        <CertificatePreview
          certificate={previewCert}
          onClose={() => setPreviewCert(null)}
        />
      )}

      {showClaimModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
            <h2 className="text-lg font-bold text-[#173F3A]">
              Claim Verified Certificate
            </h2>
            <p className="mt-1 text-xs text-[#242B28]/70">
              Eligibility is verified strictly against your completed backend records.
            </p>
            <form onSubmit={handleClaim} className="mt-4 space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#242B28]">
                  Certificate Type
                </label>
                <select
                  value={claimForm.certificate_type}
                  onChange={(e) =>
                    setClaimForm({ ...claimForm, certificate_type: e.target.value })
                  }
                  className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                >
                  <option value="course_completion">Course Completion</option>
                  <option value="roadmap_completion">Roadmap Completion</option>
                  <option value="skill_exchange">Skill Exchange</option>
                  <option value="mentorship">Mentorship Completion</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#242B28]">
                  Program / Course / Roadmap ID
                </label>
                <input
                  type="text"
                  required
                  value={claimForm.entity_id}
                  onChange={(e) =>
                    setClaimForm({ ...claimForm, entity_id: e.target.value })
                  }
                  placeholder="Enter completed entity ID"
                  className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowClaimModal(false)}
                  className="rounded-xl px-4 py-2 text-sm font-medium text-[#242B28] hover:bg-[#F5F0E8]"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={claiming}
                  className="rounded-xl bg-[#173F3A] px-4 py-2 text-sm font-semibold text-white hover:bg-[#173F3A]/90 disabled:opacity-50"
                >
                  {claiming ? 'Verifying...' : 'Issue Certificate'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
