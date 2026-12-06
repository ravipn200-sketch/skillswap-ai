import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { Award, CheckCircle2, ShieldAlert, XCircle } from 'lucide-react';
import { verifyCertificatePublic } from '../services/certificateService';

export default function CertificateVerificationPage() {
  const { verificationCode } = useParams();
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      setError('');
      try {
        const data = await verifyCertificatePublic(verificationCode);
        setResult(data);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Verification request failed.');
      } finally {
        setLoading(false);
      }
    };
    if (verificationCode) load();
  }, [verificationCode]);

  return (
    <div className="min-h-screen bg-[#F5F0E8] px-4 py-12 sm:px-6">
      <div className="mx-auto max-w-2xl rounded-2xl bg-white p-8 shadow-sm">
        <div className="flex items-center justify-between border-b border-[#F5F0E8] pb-4">
          <div className="flex items-center gap-2">
            <Award className="h-6 w-6 text-[#173F3A]" />
            <span className="text-lg font-bold text-[#173F3A]">
              SkillSwap AI Certificate Verification
            </span>
          </div>
          <Link
            to="/"
            className="text-xs font-semibold text-[#173F3A] underline"
          >
            Home
          </Link>
        </div>

        {loading ? (
          <div className="py-12 text-center text-sm text-[#242B28]/70">
            Verifying certificate record...
          </div>
        ) : error ? (
          <div className="mt-6 rounded-xl bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        ) : !result || (!result.valid && result.status === 'invalid') ? (
          <div className="mt-6 rounded-2xl border border-red-200 bg-red-50 p-6 text-center">
            <XCircle className="mx-auto h-10 w-10 text-red-600" />
            <h1 className="mt-3 text-xl font-bold text-red-800">
              Invalid Verification Code
            </h1>
            <p className="mt-1 text-sm text-red-700">
              {result?.message ||
                'No matching certificate was found for this verification code.'}
            </p>
          </div>
        ) : (
          <div className="mt-6 space-y-5">
            <div
              className={`flex items-center gap-3 rounded-2xl p-4 ${
                result.valid
                  ? 'bg-[#D9E8C5] text-[#173F3A]'
                  : 'bg-red-50 text-red-800'
              }`}
            >
              {result.valid ? (
                <CheckCircle2 className="h-6 w-6 shrink-0" />
              ) : (
                <ShieldAlert className="h-6 w-6 shrink-0" />
              )}
              <div>
                <p className="text-sm font-bold">
                  {result.valid
                    ? 'Valid Certificate'
                    : 'Certificate Revoked'}
                </p>
                {!result.valid && result.revocation_reason && (
                  <p className="text-xs">Reason: {result.revocation_reason}</p>
                )}
              </div>
            </div>

            <div className="grid gap-4 rounded-2xl bg-[#F5F0E8]/50 p-6 text-sm sm:grid-cols-2">
              <div>
                <p className="text-xs text-[#242B28]/60">Recipient Name</p>
                <p className="font-bold text-[#173F3A]">{result.recipient_name}</p>
              </div>
              <div>
                <p className="text-xs text-[#242B28]/60">Program / Course Title</p>
                <p className="font-bold text-[#173F3A]">{result.program_title}</p>
              </div>
              <div>
                <p className="text-xs text-[#242B28]/60">Certificate Type</p>
                <p className="font-semibold capitalize text-[#242B28]">
                  {(result.certificate_type || '').replace('_', ' ')}
                </p>
              </div>
              <div>
                <p className="text-xs text-[#242B28]/60">Issuer</p>
                <p className="font-semibold text-[#242B28]">{result.issuer_name}</p>
              </div>
              <div>
                <p className="text-xs text-[#242B28]/60">Issue Date</p>
                <p className="font-semibold text-[#242B28]">
                  {result.issued_at
                    ? new Date(result.issued_at).toLocaleDateString()
                    : 'N/A'}
                </p>
              </div>
              <div>
                <p className="text-xs text-[#242B28]/60">Certificate ID</p>
                <p className="font-mono text-xs font-semibold text-[#242B28]">
                  {result.certificate_id}
                </p>
              </div>
            </div>

            {result.disclaimer && (
              <p className="text-center text-xs text-[#242B28]/60">
                {result.disclaimer}
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
