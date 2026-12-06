import { useMemo, useState } from 'react';
import { Edit2, Plus, Search, Trash2 } from 'lucide-react';
import {
  INTEREST_CATEGORIES,
  LEARNER_TARGET_LEVELS,
  POPULAR_SKILLS,
  PROFICIENCY_LEVELS,
} from '../../utils/onboardingOptions';

const EMPTY_SKILL = {
  skill_name: '',
  category: 'Technology',
  description: '',
  proficiency_level: 'Intermediate',
  teaching_experience: '',
  willing_to_teach_levels: ['Beginner', 'Intermediate'],
};

export default function Step3TeachingSkills({ skills, onChange }) {
  const [search, setSearch] = useState('');
  const [draft, setDraft] = useState(EMPTY_SKILL);
  const [editingIndex, setEditingIndex] = useState(null);
  const [error, setError] = useState('');

  const filteredCatalog = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return POPULAR_SKILLS.slice(0, 8);
    return POPULAR_SKILLS.filter(
      (s) => s.name.toLowerCase().includes(q) || s.category.toLowerCase().includes(q)
    );
  }, [search]);

  const toggleTargetLevel = (level) => {
    const current = draft.willing_to_teach_levels || [];
    const next = current.includes(level)
      ? current.filter((l) => l !== level)
      : [...current, level];
    setDraft({ ...draft, willing_to_teach_levels: next });
  };

  const handleSaveSkill = (e) => {
    e.preventDefault();
    setError('');
    const name = draft.skill_name.trim();
    if (!name) {
      setError('Please enter or select a skill name.');
      return;
    }

    const duplicate = skills.some(
      (s, idx) =>
        idx !== editingIndex && s.skill_name.toLowerCase() === name.toLowerCase()
    );
    if (duplicate) {
      setError(`"${name}" is already in your teaching skills list.`);
      return;
    }

    const entry = { ...draft, skill_name: name };
    if (editingIndex !== null) {
      const updated = [...skills];
      updated[editingIndex] = entry;
      onChange(updated);
      setEditingIndex(null);
    } else {
      onChange([...skills, entry]);
    }
    setDraft(EMPTY_SKILL);
  };

  const handleEdit = (idx) => {
    setDraft(skills[idx]);
    setEditingIndex(idx);
    setError('');
  };

  const handleRemove = (idx) => {
    onChange(skills.filter((_, i) => i !== idx));
    if (editingIndex === idx) {
      setEditingIndex(null);
      setDraft(EMPTY_SKILL);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div>
        <h2 style={{ fontSize: '1.4rem' }}>Skills you can teach (optional)</h2>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginTop: '0.25rem' }}>
          Search popular skills or add your own. You can add multiple teaching skills.
        </p>
      </div>

      {/* Quick Search Picker */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
        <div style={{ position: 'relative' }}>
          <Search
            size={16}
            style={{
              position: 'absolute',
              left: '0.9rem',
              top: '50%',
              transform: 'translateY(-50%)',
              color: 'var(--color-text-muted)',
            }}
          />
          <input
            type="text"
            className="form-input"
            style={{ paddingLeft: '2.4rem' }}
            placeholder="Search skills to prefill (e.g., Python, UI/UX, Guitar)..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
          {filteredCatalog.map((item) => (
            <button
              key={item.name}
              type="button"
              className="badge badge-accent"
              style={{ border: 'none', cursor: 'pointer' }}
              onClick={() =>
                setDraft((prev) => ({
                  ...prev,
                  skill_name: item.name,
                  category: item.category,
                }))
              }
            >
              + {item.name}
            </button>
          ))}
        </div>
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

      {/* Skill Form */}
      <form
        onSubmit={handleSaveSkill}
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
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '0.85rem',
          }}
        >
          <div className="form-field">
            <label htmlFor="teach-name" className="form-label">
              Skill name *
            </label>
            <input
              id="teach-name"
              type="text"
              className="form-input"
              placeholder="e.g., Python Programming"
              value={draft.skill_name}
              onChange={(e) => setDraft({ ...draft, skill_name: e.target.value })}
            />
          </div>

          <div className="form-field">
            <label htmlFor="teach-category" className="form-label">
              Category
            </label>
            <select
              id="teach-category"
              className="form-input"
              value={draft.category}
              onChange={(e) => setDraft({ ...draft, category: e.target.value })}
            >
              {INTEREST_CATEGORIES.map((cat) => (
                <option key={cat} value={cat}>
                  {cat}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="teach-prof" className="form-label">
              Proficiency level
            </label>
            <select
              id="teach-prof"
              className="form-input"
              value={draft.proficiency_level}
              onChange={(e) => setDraft({ ...draft, proficiency_level: e.target.value })}
            >
              {PROFICIENCY_LEVELS.map((lvl) => (
                <option key={lvl} value={lvl}>
                  {lvl}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-field">
          <label htmlFor="teach-desc" className="form-label">
            Description
          </label>
          <textarea
            id="teach-desc"
            rows={2}
            className="form-input"
            placeholder="What topics or projects can you help learners master?"
            value={draft.description}
            onChange={(e) => setDraft({ ...draft, description: e.target.value })}
          />
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
            gap: '0.85rem',
            alignItems: 'end',
          }}
        >
          <div className="form-field">
            <label htmlFor="teach-exp" className="form-label">
              Teaching experience
            </label>
            <input
              id="teach-exp"
              type="text"
              className="form-input"
              placeholder="e.g., 2 years mentoring peers"
              value={draft.teaching_experience}
              onChange={(e) => setDraft({ ...draft, teaching_experience: e.target.value })}
            />
          </div>

          <div className="form-field">
            <span className="form-label">Willing to teach</span>
            <div style={{ display: 'flex', gap: '0.45rem', flexWrap: 'wrap' }}>
              {LEARNER_TARGET_LEVELS.map((lvl) => {
                const active = (draft.willing_to_teach_levels || []).includes(lvl);
                return (
                  <button
                    key={lvl}
                    type="button"
                    onClick={() => toggleTargetLevel(lvl)}
                    className={`badge ${active ? 'badge-success' : 'badge-secondary'}`}
                    style={{ border: 'none', cursor: 'pointer', opacity: active ? 1 : 0.6 }}
                  >
                    {lvl}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '0.6rem' }}>
          <button type="submit" className="btn btn-secondary">
            <Plus size={16} />
            {editingIndex !== null ? 'Update teaching skill' : 'Add teaching skill'}
          </button>
          {editingIndex !== null && (
            <button
              type="button"
              className="btn btn-outline"
              onClick={() => {
                setEditingIndex(null);
                setDraft(EMPTY_SKILL);
              }}
            >
              Cancel edit
            </button>
          )}
        </div>
      </form>

      {/* Added Skills List */}
      {skills.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
          <span className="form-label">Added teaching skills ({skills.length})</span>
          {skills.map((skill, idx) => (
            <div
              key={skill.skill_name}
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
                  {skill.skill_name}{' '}
                  <span className="badge badge-accent" style={{ marginLeft: '0.35rem' }}>
                    {skill.proficiency_level}
                  </span>
                </div>
                <div style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)' }}>
                  {skill.category}
                  {skill.teaching_experience ? ` • ${skill.teaching_experience}` : ''}
                </div>
              </div>
              <div style={{ display: 'flex', gap: '0.4rem' }}>
                <button
                  type="button"
                  className="btn btn-outline"
                  style={{ padding: '0.4rem 0.65rem' }}
                  onClick={() => handleEdit(idx)}
                  aria-label={`Edit ${skill.skill_name}`}
                >
                  <Edit2 size={14} />
                </button>
                <button
                  type="button"
                  className="btn btn-outline"
                  style={{ padding: '0.4rem 0.65rem' }}
                  onClick={() => handleRemove(idx)}
                  aria-label={`Remove ${skill.skill_name}`}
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
