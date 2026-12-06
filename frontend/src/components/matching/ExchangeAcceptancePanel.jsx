import { CheckCircle2, Clock, XCircle } from 'lucide-react';

export default function ExchangeAcceptancePanel({
  participants = [],
  acceptanceStatus = {},
  currentUserId,
  status,
  busy,
  onRespond,
}) {
  const myDecision = acceptanceStatus[currentUserId] || 'pending';
  const canRespond =
    !['active', 'rejected', 'cancelled', 'expired', 'reported'].includes(status) &&
    myDecision === 'pending';

  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
        <h2 style={{ fontSize: '1.2rem' }}>Participant Acceptance</h2>
        <span className={`badge ${status === 'active' ? 'badge-success' : 'badge-secondary'}`}>
          Status: {status}
        </span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem' }}>
        {participants.map((p) => {
          const state = acceptanceStatus[p.user_id] || 'pending';
          return (
            <div
              key={p.user_id}
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                padding: '0.65rem 0.9rem',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-bg-elevated)',
                border: '1px solid var(--color-border)',
              }}
            >
              <strong style={{ color: 'var(--color-primary)' }}>
                {p.full_name} {p.user_id === currentUserId ? '(You)' : ''}
              </strong>
              <span
                className={`badge ${
                  state === 'accepted'
                    ? 'badge-success'
                    : state === 'rejected'
                      ? 'badge-danger'
                      : 'badge-warning'
                }`}
              >
                {state === 'accepted' && <CheckCircle2 size={13} />}
                {state === 'rejected' && <XCircle size={13} />}
                {state === 'pending' && <Clock size={13} />}
                {state}
              </span>
            </div>
          );
        })}
      </div>

      {canRespond && (
        <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
          <button
            type="button"
            className="btn btn-primary"
            disabled={busy}
            onClick={() => onRespond('accept')}
          >
            <CheckCircle2 size={16} />
            Accept Exchange
          </button>
          <button
            type="button"
            className="btn btn-outline"
            disabled={busy}
            onClick={() => onRespond('reject')}
          >
            <XCircle size={16} />
            Decline
          </button>
        </div>
      )}
    </section>
  );
}
