import { Calendar, Clock, Users } from 'lucide-react';

export default function UpcomingSessions({ sessions = [] }) {
  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Calendar size={19} color="var(--color-primary)" />
          <h2 style={{ fontSize: '1.18rem' }}>Upcoming Sessions</h2>
        </div>
        <span className="badge badge-secondary">{sessions.length} scheduled</span>
      </div>

      {sessions.length === 0 ? (
        <div
          style={{
            padding: '1.4rem 1.1rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px dashed var(--color-border-strong)',
            textAlign: 'center',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '0.45rem',
          }}
        >
          <Users size={20} color="var(--color-primary)" />
          <strong style={{ fontSize: '0.94rem', color: 'var(--color-primary)' }}>
            No upcoming sessions
          </strong>
          <p style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>
            Scheduled mentorship and peer-exchange sessions will appear here.
          </p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
          {sessions.map((session) => (
            <div
              key={session.id}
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
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem' }}>
                <strong style={{ fontSize: '0.92rem', color: 'var(--color-primary)' }}>
                  {session.title}
                </strong>
                <span className="badge badge-success">{session.status}</span>
              </div>
              <div style={{ fontSize: '0.83rem', color: 'var(--color-text-muted)' }}>
                {session.session_type} with <strong>{session.participant}</strong>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                <Clock size={13} />
                <span>
                  {session.date_label} {session.time_label ? `• ${session.time_label}` : ''}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
