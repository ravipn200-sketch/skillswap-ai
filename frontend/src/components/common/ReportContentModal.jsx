import { useState } from 'react';
import { Flag, X } from 'lucide-react';
import { submitReport } from '../../services/messagingService';

export default function ReportContentModal({ targetType, targetId, onClose, onReported }) {
  const [reason, setReason] = useState('inappropriate');
  const [details, setDetails] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await submitReport({ target_type: targetType, target_id: targetId, reason, details });
      onReported?.();
      onClose();
    } catch (err) {
      setError(err.message || 'Unable to submit report.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(23, 63, 58, 0.45)',
        display: 'grid',
        placeItems: 'center',
        padding: '1rem',
        zIndex: 80,
      }}
      onClick={onClose}
    >
      <form
        onSubmit={handleSubmit}
        className="card"
        style={{ maxWidth: '440px', width: '100%', display: 'flex', flexDirection: 'column', gap: '1rem' }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ fontSize: '1.2rem' }}>Report Content</h2>
          <button type="button" className="btn btn-outline" style={{ padding: '0.3rem' }} onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        {error && (
          <div style={{ padding: '0.7rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.86rem' }}>
            {error}
          </div>
        )}

        <select className="form-input" value={reason} onChange={(e) => setReason(e.target.value)}>
          <option value="spam">Spam</option>
          <option value="harassment">Harassment</option>
          <option value="inappropriate">Inappropriate content</option>
          <option value="misleading">Misleading information</option>
          <option value="impersonation">Impersonation</option>
          <option value="other">Other</option>
        </select>

        <textarea
          rows={3}
          className="form-input"
          placeholder="Optional details for moderators..."
          value={details}
          onChange={(e) => setDetails(e.target.value)}
        />

        <button type="submit" className="btn btn-primary" disabled={submitting}>
          <Flag size={15} />
          {submitting ? 'Submitting...' : 'Submit Report'}
        </button>
      </form>
    </div>
  );
}
