import { motion } from 'framer-motion';
import { AlertCircle, Inbox, Loader2, RefreshCw } from 'lucide-react';

export function LoadingState({ message = 'Loading...' }) {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="card"
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '0.75rem',
        padding: '3rem 1.5rem',
        textAlign: 'center',
      }}
    >
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
        style={{ color: 'var(--color-primary)' }}
      >
        <Loader2 size={28} />
      </motion.div>
      <p style={{ color: 'var(--color-text-muted)', fontWeight: 500 }}>{message}</p>
    </motion.div>
  );
}

export function ErrorState({
  title = 'Something went wrong',
  message = 'We could not load this section right now.',
  onRetry,
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="card"
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '0.75rem',
        padding: '2.5rem 1.5rem',
        textAlign: 'center',
        borderColor: 'rgba(180, 60, 60, 0.25)',
      }}
    >
      <div
        style={{
          width: '46px',
          height: '46px',
          borderRadius: 'var(--radius-pill)',
          backgroundColor: 'var(--color-danger-bg)',
          color: 'var(--color-danger)',
          display: 'grid',
          placeItems: 'center',
        }}
      >
        <AlertCircle size={22} />
      </div>
      <h3 style={{ fontSize: '1.1rem' }}>{title}</h3>
      <p style={{ color: 'var(--color-text-muted)', maxWidth: '420px', fontSize: '0.95rem' }}>
        {message}
      </p>
      {onRetry && (
        <button type="button" className="btn btn-outline" onClick={onRetry}>
          <RefreshCw size={16} />
          Try again
        </button>
      )}
    </motion.div>
  );
}

export function EmptyState({
  title = 'Nothing here yet',
  description = 'Once data is added, it will appear in this space.',
  action,
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="card"
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '0.75rem',
        padding: '2.75rem 1.5rem',
        textAlign: 'center',
        backgroundColor: 'var(--color-bg-elevated)',
      }}
    >
      <div
        style={{
          width: '48px',
          height: '48px',
          borderRadius: 'var(--radius-pill)',
          backgroundColor: 'var(--color-accent)',
          color: 'var(--color-primary)',
          display: 'grid',
          placeItems: 'center',
        }}
      >
        <Inbox size={22} />
      </div>
      <h3 style={{ fontSize: '1.1rem' }}>{title}</h3>
      <p style={{ color: 'var(--color-text-muted)', maxWidth: '420px', fontSize: '0.95rem' }}>
        {description}
      </p>
      {action}
    </motion.div>
  );
}
