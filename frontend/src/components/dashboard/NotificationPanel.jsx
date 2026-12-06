import { Bell } from 'lucide-react';

export default function NotificationPanel({ notifications = [], unreadCount = 0 }) {
  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Bell size={19} color="var(--color-primary)" />
          <h2 style={{ fontSize: '1.18rem' }}>Notifications</h2>
        </div>
        {unreadCount > 0 && (
          <span className="badge badge-secondary">{unreadCount} unread</span>
        )}
      </div>

      {notifications.length === 0 ? (
        <div
          style={{
            padding: '1.3rem 1rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            textAlign: 'center',
            fontSize: '0.88rem',
            color: 'var(--color-text-muted)',
          }}
        >
          You are all caught up. New session alerts and updates will show here.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          {notifications.map((item) => (
            <div
              key={item.id}
              style={{
                padding: '0.8rem 0.95rem',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: item.is_read ? 'var(--color-bg-elevated)' : 'var(--color-accent)',
                border: '1px solid var(--color-border)',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.25rem',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem' }}>
                <strong style={{ fontSize: '0.88rem', color: 'var(--color-primary)' }}>
                  {item.title}
                </strong>
                {!item.is_read && <span className="badge badge-secondary">New</span>}
              </div>
              <p style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
                {item.message}
              </p>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
