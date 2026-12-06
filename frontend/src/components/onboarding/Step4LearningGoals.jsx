import { useState } from 'react';
import { Edit2, Plus, Trash2 } from 'lucide-react';
import {
  LEARNING_DURATIONS,
  POPULAR_SKILLS,
  PRIORITY_LEVELS,
  PROFICIENCY_LEVELS,
} from '../../utils/onboardingOptions';

const EMPTY_GOAL = {
  skill_name: '',
  current_proficiency: 'Beginner',
  target_proficiency: 'Intermediate',
  priority: 'Medium',
  description: '',
  preferred_duration: '4-8 weeks',
};

export default function Step4LearningGoals({ goals, onChange }) {
  const [draft, setDraft] = useState(EMPTY_GOAL);
  const [editingIndex, setEditingIndex] = useState(null);
  const [error, setError] = useState('');

  const handleSaveGoal = (e) => {
    e.preventDefault();
    setError('');
    const name = draft.skill_name.trim();
    if (!name) {
      setError('Please enter a skill or subject you want to learn.');
      return;
    }

    const duplicate = goals.some(
      (g, idx) =>
        idx !== editingIndex && g.skill_name.toLowerCase() === name.toLowerCase()
    );
    if (duplicate) {
      setError(`"${name}" is already in your learning goals.`);
      return;
    }

    const entry = { ...draft, skill_name: name };
    if (editingIndex !== null) {
      const updated = [...goals];
      updated[editingIndex] = entry;
      onChange(updated);
      setEditingIndex(null);
    } else {
      onChange([...goals, entry]);
    }
    setDraft(EMPTY_GOAL);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div>
        <h2 style={{ fontSize: '1.4rem' }}>Skills you want to learn *</h2>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginTop: '0.25rem' }}>
          Add at least one learning goal so SkillSwap AI can match you with mentors and courses.
        </p>
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
        {POPULAR_SKILLS.slice(0, 7).map((item) => (
          <button
            key={item.name}
            type="button"
            className="badge badge-accent"
            style={{ border: 'none', cursor: 'pointer' }}
            onClick={() => setDraft((prev) => ({ ...prev, skill_name: item.name }))}
          >
            + {item.name}
          </button>
        ))}
      </div>

      {error && (
        <div
          role="alert"
          style={{
            padding: '0.75rem 1rem',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'var(--color-danger-bg)',
            color: 'var(--color-danger)',
            fontSize: '0.88rem',
          }}
        >
          {error}
        </div>
      )}

      <form
        onSubmit={handleSaveGoal}
        style={{
          padding: '1.15rem',
          borderRadius: 'var(--radius-md)',
          backgroundColor: 'var(--color-bg-elevated)',
          border: '1px solid var(--color-border)',
          display: 'flex',
          flexDirection: 'column',
          gap: '0.9rem',
        }}
      >
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))',
            gap: '0.85rem',
          }}
        >
          <div className="form-field">
            <label htmlFor="learn-name" className="form-label">
              Skill or subject *
            </label>
            <input
              id="learn-name"
              type="text"
              className="form-input"
              placeholder="e.g., Data Science & ML"
              value={draft.skill_name}
              onChange={(e) => setDraft({ ...draft, skill_name: e.target.value })}
            />
          </div>

          <div className="form-field">
            <label htmlFor="learn-current" className="form-label">
              Current level
            </label>
            <select
              id="learn-current"
              className="form-input"
              value={draft.current_proficiency}
              onChange={(e) => setDraft({ ...draft, current_proficiency: e.target.value })}
            >
              {PROFICIENCY_LEVELS.map((lvl) => (
                <option key={lvl} value={lvl}>
                  {lvl}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="learn-target" className="form-label">
              Target level
            </label>
            <select
              id="learn-target"
              className="form-input"
              value={draft.target_proficiency}
              onChange={(e) => setDraft({ ...draft, target_proficiency: e.target.value })}
            >
              {PROFICIENCY_LEVELS.map((lvl) => (
                <option key={lvl} value={lvl}>
                  {lvl}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))',
            gap: '0.85rem',
          }}
        >
          <div className="form-field">
            <label htmlFor="learn-priority" className="form-label">
              Priority
            </label>
            <select
              id="learn-priority"
              className="form-input"
              value={draft.priority}
              onChange={(e) => setDraft({ ...draft, priority: e.target.value })}
            >
              {PRIORITY_LEVELS.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="learn-duration" className="form-label">
              Preferred learning duration
            </label>
            <select
              id="learn-duration"
              className="form-input"
              value={draft.preferred_duration}
              onChange={(e) => setDraft({ ...draft, preferred_duration: e.target.value })}
            >
              {LEARNING_DURATIONS.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-field">
          <label htmlFor="learn-desc" className="form-label">
            Learning goal description
          </label>
          <textarea
            id="learn-desc"
            rows={2}
            className="form-input"
            placeholder="What do you want to build or achieve with this skill?"
            value={draft.description}
            onChange={(e) => setDraft({ ...draft, description: e.target.value })}
          />
        </div>

        <div style={{ display: 'flex', gap: '0.6rem' }}>
          <button type="submit" className="btn btn-secondary">
            <Plus size={16} />
            {editingIndex !== null ? 'Update learning goal' : 'Add learning goal'}
          </button>
          {editingIndex !== null && (
            <button
              type="button"
              className="btn btn-outline"
              onClick={() => {
                setEditingIndex(null);
                setDraft(EMPTY_GOAL);
              }}
            >
              Cancel edit
            </button>
          )}
        </div>
      </form>

      {goals.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
          <span className="form-label">Your learning goals ({goals.length})</span>
          {goals.map((goal, idx) => (
            <div
              key={goal.skill_name}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '1rem',
                padding: '0.85rem 1rem',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
              }}
            >
              <div>
                <div style={{ fontWeight: 700, color: 'var(--color-primary)' }}>
                  {goal.skill_name}{' '}
                  <span className="badge badge-secondary" style={{ marginLeft: '0.35rem' }}>
                    {goal.priority} Priority
                  </span>
                </div>
                <div style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>
                  {goal.current_proficiency} → {goal.target_proficiency} &bull;{' '}
                  {goal.preferred_duration}
                </div>
              </div>
              <div style={{ display: 'flex', gap: '0.4rem' }}>
                <button
                  type="button"
                  className="btn btn-outline"
                  style={{ padding: '0.4rem 0.65rem' }}
                  onClick={() => {
                    setDraft(goals[idx]);
                    setEditingIndex(idx);
                    setError('');
                  }}
                  aria-label={`Edit ${goal.skill_name}`}
                >
                  <Edit2 size={14} />
                </button>
                <button
                  type="button"
                  className="btn btn-outline"
                  style={{ padding: '0.4rem 0.65rem' }}
                  onClick={() => onChange(goals.filter((_, i) => i !== idx))}
                  aria-label={`Remove ${goal.skill_name}`}
                >
                  <Trash2 size={14} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
