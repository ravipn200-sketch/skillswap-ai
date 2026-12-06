import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Bookmark, CheckCircle2, Users } from 'lucide-react';

export default function SkillCard({ skill, onToggleSave, savingId }) {
  const isSaving = savingId === skill.skill_id;

  return (
    <motion.article
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="card card-interactive"
      style={{
        display: 'flex',
        flexDirection: 'column',
        gap: '0.75rem',
        padding: '1.25rem',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.5rem', flexWrap: 'wrap' }}>
        <span className="badge badge-accent">{skill.category}</span>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
          <span className="badge badge-secondary">{skill.difficulty_level}</span>
          {skill.is_verified ? (
            <span title="Verified catalog skill" style={{ color: 'var(--color-success)', display: 'grid', placeItems: 'center' }}>
              <CheckCircle2 size={16} />
            </span>
          ) : (
            <span className="badge badge-warning">Pending review</span>
          )}
        </div>
      </div>

      <h3 style={{ fontSize: '1.12rem' }}>{skill.name}</h3>

      <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)', flex: 1 }}>
        {skill.description}
      </p>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem' }}>
        {(skill.supported_proficiency_levels || []).map((lvl) => (
          <span
            key={lvl}
            style={{
              fontSize: '0.74rem',
              padding: '0.2rem 0.55rem',
              borderRadius: 'var(--radius-pill)',
              backgroundColor: 'var(--color-bg-elevated)',
              border: '1px solid var(--color-border)',
              color: 'var(--color-text-muted)',
            }}
          >
            {lvl}
          </span>
        ))}
      </div>

      {skill.learner_count > 0 && (
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
          <Users size={14} />
          <span>{skill.learner_count} active learners</span>
        </div>
      )}

      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', paddingTop: '0.35rem' }}>
        <Link
          to={`/dashboard/explore/${skill.skill_id}`}
          className="btn btn-primary"
          style={{ flex: 1, padding: '0.55rem 0.9rem', fontSize: '0.86rem' }}
        >
          View Details
          <ArrowRight size={15} />
        </Link>

        {onToggleSave && (
          <button
            type="button"
            className={`btn ${skill.is_saved ? 'btn-secondary' : 'btn-outline'}`}
            style={{ padding: '0.55rem 0.75rem' }}
            onClick={() => onToggleSave(skill)}
            disabled={isSaving}
            aria-label={skill.is_saved ? `Remove ${skill.name} from saved` : `Save ${skill.name}`}
            title={skill.is_saved ? 'Saved' : 'Save skill'}
          >
            <Bookmark size={16} fill={skill.is_saved ? 'currentColor' : 'none'} />
          </button>
        )}
      </div>
    </motion.article>
  );
}
