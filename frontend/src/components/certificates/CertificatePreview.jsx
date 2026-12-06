import React from 'react';
import { Award, Printer, X } from 'lucide-react';

export default function CertificatePreview({ certificate, onClose }) {
  if (!certificate) return null;
  const verifyUrl = `${window.location.origin}/verify/${certificate.verification_code}`;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 overflow-y-auto">
      <div className="w-full max-w-4xl rounded-2xl bg-white p-6 shadow-2xl">
        <div className="mb-4 flex items-center justify-between print:hidden">
          <h2 className="text-lg font-bold text-[#173F3A]">Certificate Preview</h2>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => window.print()}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#173F3A] px-3 py-1.5 text-xs font-semibold text-white hover:bg-[#173F3A]/90"
            >
              <Printer className="h-3.5 w-3.5" />
              Print A4
            </button>
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl p-1.5 text-[#242B28]/70 hover:bg-[#F5F0E8]"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        </div>

        {/* Printable A4 Landscape Ratio Container */}
        <div className="relative overflow-hidden rounded-xl border-4 border-[#173F3A] bg-[#F5F0E8] p-8 sm:p-12">
          <div className="rounded-lg border-2 border-[#D9E8C5] bg-white/75 p-8 text-center">
            <div className="flex items-center justify-between border-b border-[#173F3A]/15 pb-4">
              <div className="flex items-center gap-2 text-left">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#173F3A] text-white">
                  <Award className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-sm font-extrabold tracking-wide text-[#173F3A]">
                    SKILLSWAP AI
                  </p>
                  <p className="text-[10px] text-[#242B28]/65">
                    Learn Anything. Teach Something. Grow Together.
                  </p>
                </div>
              </div>
              <span className="rounded-full bg-[#E9A58D]/30 px-3 py-1 text-xs font-bold uppercase tracking-wider text-[#173F3A]">
                Certificate of Completion
              </span>
            </div>

            <p className="mt-8 text-sm text-[#242B28]/75">This is to certify that</p>
            <h1 className="mt-2 text-3xl font-extrabold text-[#173F3A] sm:text-4xl">
              {certificate.recipient_name_snapshot}
            </h1>
            <div className="mx-auto mt-2 h-0.5 w-48 bg-[#E9A58D]" />

            <p className="mt-5 text-sm text-[#242B28]/80">
              has successfully completed all verified requirements for
            </p>
            <h2 className="mt-2 text-xl font-bold text-[#173F3A] sm:text-2xl">
              {certificate.entity_title_snapshot}
            </h2>

            <div className="mt-10 flex flex-col items-start justify-between gap-4 border-t border-[#173F3A]/15 pt-5 text-left text-xs text-[#242B28]/75 sm:flex-row sm:items-end">
              <div className="space-y-1">
                <p className="font-semibold text-[#173F3A]">
                  Issued by {certificate.issuer_name || 'SkillSwap AI'}
                </p>
                <p>
                  Issue Date:{' '}
                  {certificate.issued_at
                    ? new Date(certificate.issued_at).toLocaleDateString()
                    : 'N/A'}
                </p>
                <p>Certificate ID: {certificate.certificate_id}</p>
              </div>
              <div className="text-left sm:text-right">
                <p className="font-semibold text-[#173F3A]">Verification Link</p>
                <p className="break-all text-[11px] text-[#242B28]/70">{verifyUrl}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
