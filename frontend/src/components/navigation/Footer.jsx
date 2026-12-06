export default function Footer() {
  return (
    <footer
      style={{
        borderTop: '1px solid var(--color-border)',
        padding: '2rem 0',
        marginTop: 'auto',
        backgroundColor: 'var(--color-bg-elevated)',
      }}
    >
      <div
        className="container"
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '1rem',
          fontSize: '0.9rem',
          color: 'var(--color-text-muted)',
        }}
      >
        <span>
          <strong style={{ color: 'var(--color-primary)' }}>SkillSwap AI</strong> — Universal
          Learning &amp; Knowledge Exchange
        </span>
        <span>Foundation Platform &bull; FastAPI + React + MongoDB</span>
      </div>
    </footer>
  );
}
