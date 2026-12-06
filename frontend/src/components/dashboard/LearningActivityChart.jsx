import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { BarChart3 } from 'lucide-react';

export default function LearningActivityChart({ activity }) {
  const hasData = Boolean(activity?.has_data && activity?.weekly_hours?.length > 0);

  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem' }}>
        <div>
          <h2 style={{ fontSize: '1.25rem' }}>Weekly Learning Activity</h2>
          <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
            Hours logged across your learning sessions this week.
          </p>
        </div>
        {hasData && (
          <span className="badge badge-accent">{activity.total_hours}h total</span>
        )}
      </div>

      {!hasData ? (
        <div
          style={{
            padding: '2.25rem 1.25rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px dashed var(--color-border-strong)',
            textAlign: 'center',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '0.55rem',
          }}
        >
          <div
            style={{
              width: '44px',
              height: '44px',
              borderRadius: '50%',
              backgroundColor: 'var(--color-primary-soft)',
              color: 'var(--color-primary)',
              display: 'grid',
              placeItems: 'center',
            }}
          >
            <BarChart3 size={20} />
          </div>
          <strong style={{ color: 'var(--color-primary)' }}>No learning activity recorded yet</strong>
          <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)', maxWidth: '360px' }}>
            Complete a lesson, peer exchange, or study session to see your weekly chart here.
          </p>
        </div>
      ) : (
        <div style={{ width: '100%', height: 240 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={activity.weekly_hours} margin={{ top: 10, right: 12, left: -16, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(36, 43, 40, 0.08)" />
              <XAxis dataKey="day" tick={{ fill: '#5A6460', fontSize: 12 }} />
              <YAxis tick={{ fill: '#5A6460', fontSize: 12 }} unit="h" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#FFFFFF',
                  borderColor: 'rgba(36, 43, 40, 0.12)',
                  borderRadius: '12px',
                  fontSize: '0.85rem',
                }}
              />
              <Bar dataKey="hours" fill="#173F3A" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}
