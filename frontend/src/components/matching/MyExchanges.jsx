import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';

export default function MyExchanges({ direct = [], circular = [] }) {
  const hasAny = direct.length > 0 || circular.length > 0;
  if (!hasAny) return null;

  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <h2 style={{ fontSize: '1.25rem' }}>Your Active &amp; Proposed Exchanges</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        {direct.map((m) => (
          <div
            key={m.match_id}
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '0.65rem',
              padding: '0.8rem 1rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--color-bg-elevated)',
              border: '1px solid var(--color-border)',
            }}
          >
            <div>
              <strong style={{ color: 'var(--color-primary)' }}>
                Direct Swap: {m.offered_skill_name} ⇄ {m.requested_skill_name}
              </strong>
              <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
                Compatibility: {Math.round(m.compatibility_score)}%
              </div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <span className={`badge ${m.status === 'active' ? 'badge-success' : 'badge-secondary'}`}>
                {m.status}
              </span>
              <Link to={`/dashboard/skill-exchange/matches/${m.match_id}`} className="btn btn-outline" style={{ padding: '0.35rem 0.7rem', fontSize: '0.82rem' }}>
                Open
                <ArrowRight size={14} />
              </Link>
            </div>
          </div>
        ))}

        {circular.map((c) => (
          <div
            key={c.exchange_id}
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '0.65rem',
              padding: '0.8rem 1rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--color-bg-elevated)',
              border: '1px solid var(--color-border)',
            }}
          >
            <div>
              <strong style={{ color: 'var(--color-primary)' }}>
                {c.participant_ids?.length}-Person Circular Exchange
              </strong>
              <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
                Compatibility: {Math.round(c.compatibility_score)}%
              </div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <span className={`badge ${c.status === 'active' ? 'badge-success' : 'badge-secondary'}`}>
                {c.status}
              </span>
              <Link to={`/dashboard/skill-exchange/groups/${c.exchange_id}`} className="btn btn-outline" style={{ padding: '0.35rem 0.7rem', fontSize: '0.82rem' }}>
                Open
                <ArrowRight size={14} />
              </Link>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
