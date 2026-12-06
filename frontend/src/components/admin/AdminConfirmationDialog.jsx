import React, { useState } from 'react';
import { AlertTriangle, X } from 'lucide-react';

export default function AdminConfirmationDialog({
  isOpen,
  title,
  description,
  confirmLabel = 'Confirm',
  requireReason = true,
  onConfirm,
  onClose,
  loading = false,
}) {
  const [reason, setReason] = useState('');

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    await onConfirm(reason.trim());
    setReason('');
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#E9A58D]/30 text-[#173F3A]">
              <AlertTriangle className="h-5 w-5" />
            </div>
            <h2 className="text-lg font-bold text-[#173F3A]">{title}</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1 text-[#242B28]/60 hover:bg-[#F5F0E8]"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <p className="mt-3 text-sm text-[#242B28]/80">{description}</p>

        <form onSubmit={handleSubmit} className="mt-4 space-y-4">
          {requireReason && (
            <div>
              <label className="block text-xs font-semibold text-[#242B28]">
                Administrative Reason (required for audit log)
              </label>
              <textarea
                rows={3}
                required
                minLength={5}
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                placeholder="Document the reason for this action..."
                className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
              />
            </div>
          )}

          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl px-4 py-2 text-sm font-medium text-[#242B28] hover:bg-[#F5F0E8]"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading || (requireReason && reason.trim().length < 5)}
              className="rounded-xl bg-[#173F3A] px-4 py-2 text-sm font-semibold text-white hover:bg-[#173F3A]/90 disabled:opacity-50"
            >
              {loading ? 'Processing...' : confirmLabel}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
