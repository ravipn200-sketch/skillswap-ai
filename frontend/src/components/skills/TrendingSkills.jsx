import { TrendingUp } from 'lucide-react';
import SkillCard from './SkillCard';

export default function TrendingSkills({ skills = [], onToggleSave, savingId }) {
  const engaged = skills.filter((s) => (s.learner_count || 0) + (s.teacher_count || 0) > 0);
  if (engaged.length === 0) return null;

  return (
    <section style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <TrendingUp size={20} color="var(--color-primary)" />
        <h2 style={{ fontSize: '1.35rem' }}>Trending in Community</h2>
      </div>

      <div className="explore-skills-grid">
        {engaged.slice(0, 3).map((skill) => (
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
