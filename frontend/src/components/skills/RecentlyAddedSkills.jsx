import { Clock } from 'lucide-react';
import SkillCard from './SkillCard';

export default function RecentlyAddedSkills({ skills = [], onToggleSave, savingId }) {
  if (skills.length === 0) return null;

  return (
    <section style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <Clock size={20} color="var(--color-primary)" />
        <h2 style={{ fontSize: '1.35rem' }}>Recently Added Skills</h2>
      </div>

      <div className="explore-skills-grid">
        {skills.slice(0, 3).map((skill) => (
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
