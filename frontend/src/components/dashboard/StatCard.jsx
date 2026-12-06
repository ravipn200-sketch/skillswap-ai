import { motion } from 'framer-motion';

export default function StatCard({ icon: Icon, label, value, helper, tone = 'accent' }) {
  const iconBg =
    tone === 'coral'
      ? 'var(--color-secondary-soft)'
      : tone === 'primary'
        ? 'var(--color-primary-soft)'
        : 'var(--color-accent)';

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="card card-interactive"
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: '1rem',
        padding: '1.25rem 1.35rem',
      }}
    >
      <div
        style={{
          width: '46px',
          height: '46px',
          borderRadius: '14px',
          backgroundColor: iconBg,
          color: 'var(--color-primary)',
          display: 'grid',
          placeItems: 'center',
          flexShrink: 0,
        }}
      >
        <Icon size={21} />
      </div>
      <div style={{ minWidth: 0 }}>
        <div
          style={{
            fontSize: '1.5rem',
            fontWeight: 800,
            fontFamily: 'var(--font-display)',
            color: 'var(--color-primary)',
            lineHeight: 1.15,
          }}
        >
          {value}
        </div>
        <div style={{ fontSize: '0.88rem', fontWeight: 600, color: 'var(--color-text)' }}>
          {label}
        </div>
        {helper && (
          <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
            {helper}
          </div>
        )}
      </div>
    </motion.div>
  );
}
