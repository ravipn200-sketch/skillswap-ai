export default function CompatibilityScore({ score = 0, breakdown }) {
  const rounded = Math.round(score);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.5rem' }}>
        <span style={{ fontSize: '0.84rem', fontWeight: 600, color: 'var(--color-text-muted)' }}>
          Compatibility
        </span>
        <span className="badge badge-accent" style={{ fontSize: '0.88rem' }}>
          {rounded}% Match
        </span>
      </div>

      {breakdown && (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(110px, 1fr))',
            gap: '0.35rem 0.65rem',
            fontSize: '0.76rem',
            color: 'var(--color-text-muted)',
          }}
        >
          <span>Skill: {Math.round(breakdown.skill_score)}%</span>
          <span>Proficiency: {Math.round(breakdown.proficiency_score)}%</span>
          <span>Availability: {Math.round(breakdown.availability_score)}%</span>
          <span>Language: {Math.round(breakdown.language_score)}%</span>
        </div>
      )}
    </div>
  );
}
