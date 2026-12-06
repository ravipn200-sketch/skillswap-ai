export default function CourseProgress({ completedCount = 0, totalCount = 0, percentage = 0 }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem' }}>
        <span style={{ color: 'var(--color-text-muted)' }}>
          {completedCount} of {totalCount} lessons completed
        </span>
        <strong style={{ color: 'var(--color-primary)' }}>{percentage}%</strong>
      </div>
      <div
        style={{
          height: '8px',
          borderRadius: 'var(--radius-pill)',
          backgroundColor: 'var(--color-border)',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            height: '100%',
            width: `${percentage}%`,
            backgroundColor: percentage === 100 ? 'var(--color-success)' : 'var(--color-primary)',
            transition: 'width 240ms ease',
          }}
        />
      </div>
    </div>
  );
}
