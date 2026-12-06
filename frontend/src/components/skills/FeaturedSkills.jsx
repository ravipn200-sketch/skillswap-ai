import SkillCard from './SkillCard';

export default function FeaturedSkills({ skills = [], onToggleSave, savingId }) {
  if (skills.length === 0) return null;

  return (
    <section style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div>
        <h2 style={{ fontSize: '1.35rem' }}>Featured Skills</h2>
        <p style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
          Verified skills across technology, creative arts, languages, and everyday life.
        </p>
      </div>

      <div className="explore-skills-grid">
        {skills.map((skill) => (
          <SkillCard
            key={skill.skill_id}
            skill={skill}
            onToggleSave={onToggleSave}
            savingId={savingId}
          />
        ))}
      </div>
    </section>
  );
}
