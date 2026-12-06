import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, X } from 'lucide-react';
import { submitCustomSkill } from '../../services/skillService';

export default function CustomSkillModal({ categories = [], onClose, onCreated }) {
  const [name, setName] = useState('');
  const [category, setCategory] = useState(categories[0]?.name || 'Other & Custom Skills');
  const [subcategory, setSubcategory] = useState('');
  const [description, setDescription] = useState('');
  const [difficulty, setDifficulty] = useState('Beginner');
  const [tagsRaw, setTagsRaw] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [existingMatch, setExistingMatch] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setExistingMatch(null);
    setSubmitting(true);

    try {
      const tags = tagsRaw
        .split(',')
        .map((t) => t.trim())
        .filter(Boolean);

      const created = await submitCustomSkill({
        name,
        category,
        subcategory,
        description,
        difficulty_level: difficulty,
        tags,
      });
      onCreated(created);
    } catch (err) {
      setError(err.message || 'Unable to submit custom skill.');
      if (err.details?.existing_skill) {
        setExistingMatch(err.details.existing_skill);
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Add custom skill"
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(23, 63, 58, 0.45)',
        display: 'grid',
        placeItems: 'center',
        padding: '1rem',
        zIndex: 80,
      }}
      onClick={onClose}
    >
      <div
        className="card"
        style={{
          maxWidth: '540px',
          width: '100%',
          maxHeight: '90vh',
          overflowY: 'auto',
          display: 'flex',
          flexDirection: 'column',
          gap: '1.1rem',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h2 style={{ fontSize: '1.35rem' }}>Add a Custom Skill</h2>
            <p style={{ fontSize: '0.86rem', color: 'var(--color-text-muted)' }}>
              Submit any skill not yet in the catalog. Custom skills enter moderation review.
            </p>
          </div>
          <button
            type="button"
            className="btn btn-outline"
            style={{ padding: '0.35rem' }}
            onClick={onClose}
            aria-label="Close modal"
          >
            <X size={17} />
          </button>
        </div>

        {error && (
          <div
            role="alert"
            style={{
              padding: '0.85rem 1rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--color-danger-bg)',
              color: 'var(--color-danger)',
              fontSize: '0.88rem',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.5rem',
            }}
          >
            <span>{error}</span>
            {existingMatch && (
              <Link
                to={`/dashboard/explore/${existingMatch.skill_id}`}
                className="btn btn-outline"
                style={{ width: 'fit-content', padding: '0.35rem 0.75rem', fontSize: '0.82rem' }}
                onClick={onClose}
              >
                View existing &ldquo;{existingMatch.name}&rdquo;
              </Link>
            )}
          </div>
        )}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
          <div className="form-field">
            <label htmlFor="custom-skill-name" className="form-label">
              Skill name *
            </label>
            <input
              id="custom-skill-name"
              type="text"
              required
              minLength={2}
              maxLength={80}
              className="form-input"
              placeholder="e.g., Pottery & Ceramics, Embedded Rust"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))',
              gap: '0.85rem',
            }}
          >
            <div className="form-field">
              <label htmlFor="custom-skill-cat" className="form-label">
                Category *
              </label>
              <select
                id="custom-skill-cat"
                className="form-input"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              >
                {categories.map((cat) => (
                  <option key={cat.slug} value={cat.name}>
                    {cat.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-field">
              <label htmlFor="custom-skill-diff" className="form-label">
                Difficulty level
              </label>
              <select
                id="custom-skill-diff"
                className="form-input"
                value={difficulty}
                onChange={(e) => setDifficulty(e.target.value)}
              >
                <option value="Beginner">Beginner</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Advanced">Advanced</option>
                <option value="All Levels">All Levels</option>
              </select>
            </div>
          </div>

          <div className="form-field">
            <label htmlFor="custom-skill-subcat" className="form-label">
              Subcategory (optional)
            </label>
            <input
              id="custom-skill-subcat"
              type="text"
              className="form-input"
              placeholder="e.g., Sculpture, Systems Programming"
              value={subcategory}
              onChange={(e) => setSubcategory(e.target.value)}
            />
          </div>

          <div className="form-field">
            <label htmlFor="custom-skill-desc" className="form-label">
              Description *
            </label>
            <textarea
              id="custom-skill-desc"
              required
              minLength={10}
              maxLength={600}
              rows={3}
              className="form-input"
              placeholder="Describe what someone will learn or practice in this skill..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
          </div>

          <div className="form-field">
            <label htmlFor="custom-skill-tags" className="form-label">
              Tags (comma-separated)
            </label>
            <input
              id="custom-skill-tags"
              type="text"
              className="form-input"
              placeholder="e.g., ceramics, clay, wheel throwing"
              value={tagsRaw}
              onChange={(e) => setTagsRaw(e.target.value)}
            />
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.65rem', paddingTop: '0.25rem' }}>
            <button type="button" className="btn btn-outline" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary" disabled={submitting}>
              <Plus size={16} />
              {submitting ? 'Submitting...' : 'Submit Skill'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
