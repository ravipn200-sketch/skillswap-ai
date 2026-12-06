import { Link } from 'react-router-dom';
import { Award, Edit3, Target } from 'lucide-react';

export default function MySkills({ teachingSkills = [], learningGoals = [] }) {
  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <h2 style={{ fontSize: '1.25rem' }}>My Skills</h2>
          <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
            Loaded directly from your saved onboarding profile.
          </p>
        </div>
        <Link
          to="/onboarding?step=3"
          className="btn btn-outline"
          style={{ padding: '0.48rem 0.95rem', fontSize: '0.85rem' }}
        >
          <Edit3 size={15} />
          Edit Skills
        </Link>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
          gap: '1rem',
        }}
      >
        {/* Skills I Can Teach */}
        <div
          style={{
            padding: '1.1rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px solid var(--color-border)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.75rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--color-primary)' }}>
            <Award size={18} />
            <h3 style={{ fontSize: '1.02rem' }}>Skills I Can Teach</h3>
          </div>

          {teachingSkills.length === 0 ? (
            <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
              No teaching skills added yet. Add skills you would like to share with peers.
            </p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem' }}>
              {teachingSkills.map((skill) => (
                <div
                  key={skill.skill_name}
                  style={{
                    padding: '0.65rem 0.85rem',
                    borderRadius: 'var(--radius-sm)',
                    backgroundColor: 'var(--color-surface)',
                    border: '1px solid var(--color-border)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: '0.5rem',
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--color-primary)' }}>
                      {skill.skill_name}
                    </div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
                      {skill.category}
                    </div>
                  </div>
                  <span className="badge badge-accent">{skill.proficiency_level}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Skills I Want to Learn */}
        <div
          style={{
            padding: '1.1rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px solid var(--color-border)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.75rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--color-primary)' }}>
            <Target size={18} />
            <h3 style={{ fontSize: '1.02rem' }}>Skills I Want to Learn</h3>
          </div>

          {learningGoals.length === 0 ? (
            <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
              No learning goals saved yet. Add your target skills in onboarding.
            </p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem' }}>
              {learningGoals.map((goal) => (
                <div
                  key={goal.skill_name}
                  style={{
                    padding: '0.65rem 0.85rem',
                    borderRadius: 'var(--radius-sm)',
                    backgroundColor: 'var(--color-surface)',
                    border: '1px solid var(--color-border)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: '0.5rem',
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--color-primary)' }}>
                      {goal.skill_name}
                    </div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
                      {goal.current_proficiency} → {goal.target_proficiency}
                    </div>
                  </div>
                  <span className="badge badge-secondary">{goal.priority}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
