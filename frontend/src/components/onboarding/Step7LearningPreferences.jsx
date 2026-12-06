import { Check } from 'lucide-react';
import { LEARNING_FORMATS, SESSION_DURATIONS } from '../../utils/onboardingOptions';

const EXPERIENCE_PREFERENCES = [
  'Structured step-by-step curriculum',
  'Hands-on projects & code/work reviews',
  'Conversational peer practice',
  'Mix of AI guidance and live mentors',
];

export default function Step7LearningPreferences({ preferences, onChange }) {
  const toggleFormat = (format) => {
    const current = preferences.formats || [];
    const next = current.includes(format)
      ? current.filter((f) => f !== format)
      : [...current, format];
    onChange({ ...preferences, formats: next });
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div>
        <h2 style={{ fontSize: '1.4rem' }}>How do you learn best? *</h2>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginTop: '0.25rem' }}>
          Select all learning formats that match your style.
        </p>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '0.75rem',
        }}
      >
        {LEARNING_FORMATS.map((format) => {
          const selected = (preferences.formats || []).includes(format);
          return (
            <button
              key={format}
              type="button"
              onClick={() => toggleFormat(format)}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '0.5rem',
                padding: '0.9rem 1rem',
                borderRadius: 'var(--radius-md)',
                border: selected
                  ? '2px solid var(--color-primary)'
                  : '1px solid var(--color-border-strong)',
                backgroundColor: selected ? 'var(--color-accent)' : 'var(--color-bg-elevated)',
                color: selected ? 'var(--color-primary)' : 'var(--color-text)',
                fontWeight: selected ? 700 : 500,
                cursor: 'pointer',
                textAlign: 'left',
              }}
            >
              <span>{format}</span>
              {selected && <Check size={16} />}
            </button>
          );
        })}
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
          gap: '1rem',
        }}
      >
        <div className="form-field">
          <label htmlFor="pref-exp" className="form-label">
            Learning experience preference
          </label>
          <select
            id="pref-exp"
            className="form-input"
            value={preferences.experience_preference || ''}
            onChange={(e) => onChange({ ...preferences, experience_preference: e.target.value })}
          >
            <option value="">Select a style...</option>
            {EXPERIENCE_PREFERENCES.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>

        <div className="form-field">
          <label htmlFor="pref-dur" className="form-label">
            Preferred session duration
          </label>
          <select
            id="pref-dur"
            className="form-input"
            value={preferences.preferred_session_duration || '60 minutes'}
            onChange={(e) =>
              onChange({ ...preferences, preferred_session_duration: e.target.value })
            }
          >
            {SESSION_DURATIONS.map((dur) => (
              <option key={dur} value={dur}>
                {dur}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="form-field">
        <label htmlFor="pref-goals" className="form-label">
          Overall learning goals (optional)
        </label>
        <textarea
          id="pref-goals"
          rows={3}
          className="form-input"
          placeholder="What milestone would make the next 3 months a huge success for you?"
          value={preferences.learning_goals_summary || ''}
          onChange={(e) => onChange({ ...preferences, learning_goals_summary: e.target.value })}
        />
      </div>
    </div>
  );
}
