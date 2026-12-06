import { Sparkles } from 'lucide-react';

export default function MatchExplanation({ reasons = [] }) {
  if (!reasons.length) return null;

  return (
    <div
      style={{
        padding: '0.85rem 1rem',
        borderRadius: 'var(--radius-sm)',
        backgroundColor: 'var(--color-bg-elevated)',
        border: '1px solid var(--color-border)',
        display: 'flex',
        flexDirection: 'column',
        gap: '0.35rem',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.82rem', fontWeight: 700, color: 'var(--color-primary)' }}>
        <Sparkles size={14} />
        Why this match was recommended
      </div>
      <ul style={{ margin: 0, paddingLeft: '1.1rem', fontSize: '0.84rem', color: 'var(--color-text-muted)' }}>
        {reasons.map((reason, idx) => (
          <li key={idx}>{reason}</li>
        ))}
      </ul>
    </div>
  );
}
