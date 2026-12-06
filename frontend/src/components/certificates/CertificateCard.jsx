import React from 'react';
import { Award, Download, Eye, Share2, ShieldAlert, CheckCircle2 } from 'lucide-react';

export default function CertificateCard({
  certificate,
  onPreview,
  onDownload,
  onCopyLink,
  downloading,
}) {
  const isRevoked = certificate.status === 'revoked';

  return (
    <div className="flex flex-col justify-between rounded-2xl bg-white p-6 shadow-sm">
      <div>
        <div className="flex items-start justify-between gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#D9E8C5] text-[#173F3A]">
            <Award className="h-6 w-6" />
          </div>
          <span
            className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-semibold ${
              isRevoked
                ? 'bg-red-50 text-red-700'
                : 'bg-[#D9E8C5] text-[#173F3A]'
            }`}
          >
            {isRevoked ? (
              <ShieldAlert className="h-3.5 w-3.5" />
            ) : (
              <CheckCircle2 className="h-3.5 w-3.5" />
            )}
            {isRevoked ? 'Revoked' : 'Verified'}
          </span>
        </div>

        <p className="mt-3 text-[11px] font-semibold uppercase tracking-wider text-[#242B28]/55">
          {(certificate.certificate_type || '').replace('_', ' ')}
        </p>
        <h3 className="mt-1 text-lg font-bold text-[#173F3A]">
          {certificate.entity_title_snapshot}
        </h3>
        <p className="mt-1 text-xs text-[#242B28]/75">
          Recipient: {certificate.recipient_name_snapshot}
        </p>

        <div className="mt-3 space-y-1 text-xs text-[#242B28]/65">
          <p>Certificate ID: {certificate.certificate_id}</p>
          <p>
            Issued:{' '}
            {certificate.issued_at
              ? new Date(certificate.issued_at).toLocaleDateString()
              : 'N/A'}
          </p>
        </div>
      </div>

      <div className="mt-5 flex flex-wrap gap-2 border-t border-[#F5F0E8] pt-4">
        <button
          type="button"
          onClick={() => onPreview(certificate)}
          className="inline-flex items-center gap-1.5 rounded-xl bg-[#F5F0E8] px-3 py-2 text-xs font-semibold text-[#173F3A] hover:bg-[#D9E8C5]"
        >
          <Eye className="h-3.5 w-3.5" />
          Preview
        </button>

        <button
          type="button"
          disabled={downloading}
          onClick={() => onDownload(certificate.certificate_id)}
          className="inline-flex items-center gap-1.5 rounded-xl bg-[#173F3A] px-3 py-2 text-xs font-semibold text-white hover:bg-[#173F3A]/90 disabled:opacity-50"
        >
          <Download className="h-3.5 w-3.5" />
          {downloading ? 'Downloading...' : 'PDF'}
        </button>

        <button
          type="button"
          onClick={() => onCopyLink(certificate.verification_code)}
          className="inline-flex items-center gap-1.5 rounded-xl border border-[#242B28]/15 px-3 py-2 text-xs font-semibold text-[#242B28] hover:bg-[#F5F0E8]"
        >
          <Share2 className="h-3.5 w-3.5" />
          Share
        </button>
      </div>
    </div>
  );
}
