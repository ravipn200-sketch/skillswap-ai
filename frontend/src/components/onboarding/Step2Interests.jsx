import { useState } from 'react';
import { Check, Plus, X } from 'lucide-react';
import { INTEREST_CATEGORIES } from '../../utils/onboardingOptions';

export default function Step2Interests({ interests, onChange }) {
  const [customInterest, setCustomInterest] = useState('');

  const toggleInterest = (item) => {
    const exists = interests.some((i) => i.toLowerCase() === item.toLowerCase());
    if (exists) {
      onChange(interests.filter((i) => i.toLowerCase() !== item.toLowerCase()));
    } else {
      onChange([...interests, item]);
    }
  };

  const addCustomInterest = (e) => {
    e.preventDefault();
    const cleaned = customInterest.trim();
    if (!cleaned) return;
    if (!interests.some((i) => i.toLowerCase() === cleaned.toLowerCase())) {
      onChange([...interests, cleaned]);
    }
    setCustomInterest('');
  };

  const customOnly = interests.filter(
    (item) => !INTEREST_CATEGORIES.some((cat) => cat.toLowerCase() === item.toLowerCase())
  );

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div>
        <h2 style={{ fontSize: '1.4rem' }}>What topics spark your curiosity?</h2>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginTop: '0.25rem' }}>
          Select at least one category or add custom learning interests.
        </p>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))',
          gap: '0.75rem',
        }}
      >
        {INTEREST_CATEGORIES.map((category) => {
          const selected = interests.some((i) => i.toLowerCase() === category.toLowerCase());
          return (
            <button
              key={category}
              type="button"
              onClick={() => toggleInterest(category)}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '0.5rem',
                padding: '0.85rem 1rem',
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
              <span>{category}</span>
              {selected && <Check size={16} />}
            </button>
          );
        })}
      </div>

      <form
        onSubmit={addCustomInterest}
        style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}
      >
        <input
          type="text"
          className="form-input"
          style={{ flex: 1, minWidth: '220px' }}
          placeholder="Add a custom interest (e.g., Robotics, Film Editing)"
          value={customInterest}
          onChange={(e) => setCustomInterest(e.target.value)}
        />
        <button type="submit" className="btn btn-outline">
          <Plus size={16} />
          Add custom
        </button>
      </form>

      {customOnly.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          {customOnly.map((item) => (
            <span
              key={item}
              className="badge badge-secondary"
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
            >
              {item}
              <button
                type="button"
                onClick={() => toggleInterest(item)}
                aria-label={`Remove ${item}`}
                style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
              >
                <X size={13} />
              </button>
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
