import { Link } from 'react-router-dom';
import { ArrowRight, Flag, Map } from 'lucide-react';

export default function RoadmapPreview({ roadmap }) {
  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Map size={19} color="var(--color-primary)" />
          <h2 style={{ fontSize: '1.18rem' }}>Learning Roadmap</h2>
        </div>
        <span className="badge badge-accent">Focus</span>
      </div>

      {!roadmap ? (
        <div
          style={{
            padding: '1.25rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            fontSize: '0.9rem',
            color: 'var(--color-text-muted)',
          }}
        >
          Add a learning goal in onboarding to generate your roadmap preview.
        </div>
      ) : (
        <div
          style={{
            padding: '1.1rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px solid var(--color-border)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.75rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.5rem', flexWrap: 'wrap' }}>
            <strong style={{ color: 'var(--color-primary)', fontSize: '1.05rem' }}>
              {roadmap.current_goal}
            </strong>
            <span className="badge badge-secondary">{roadmap.priority} Priority</span>
          </div>

          <div style={{ fontSize: '0.86rem', color: 'var(--color-text-muted)' }}>
            Level progression: <strong>{roadmap.current_proficiency}</strong> →{' '}
            <strong>{roadmap.target_proficiency}</strong>
          </div>

          <div
            style={{
              display: 'flex',
              alignItems: 'flex-start',
              gap: '0.5rem',
              padding: '0.7rem 0.85rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--color-surface)',
              border: '1px solid var(--color-border)',
              fontSize: '0.86rem',
            }}
          >
            <Flag size={15} color="var(--color-primary)" style={{ marginTop: '0.15rem', flexShrink: 0 }} />
            <span>
              <strong>Next milestone:</strong> {roadmap.next_milestone}
            </span>
          </div>
        </div>
      )}

      <Link
        to="/dashboard/progress"
        className="btn btn-outline"
        style={{ width: '100%', padding: '0.55rem 0.9rem', fontSize: '0.86rem' }}
      >
        View Full Roadmap
        <ArrowRight size={15} />
      </Link>
    </section>
  );
}
