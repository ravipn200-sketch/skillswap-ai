export default function DashboardSkeleton() {
  const pulseStyle = {
    backgroundColor: 'rgba(23, 63, 58, 0.08)',
    borderRadius: 'var(--radius-md)',
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }} aria-busy="true">
      <div style={{ ...pulseStyle, height: '148px' }} />
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '1rem',
        }}
      >
        {[1, 2, 3, 4].map((n) => (
          <div key={n} style={{ ...pulseStyle, height: '96px' }} />
        ))}
      </div>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '1.25rem',
        }}
      >
        <div style={{ ...pulseStyle, height: '260px' }} />
        <div style={{ ...pulseStyle, height: '260px' }} />
      </div>
    </div>
  );
}
