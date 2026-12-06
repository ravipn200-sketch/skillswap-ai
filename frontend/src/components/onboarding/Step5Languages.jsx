import { useState } from 'react';
import { Check, Plus, X } from 'lucide-react';
import { LANGUAGE_OPTIONS, LANGUAGE_PROFICIENCY } from '../../utils/onboardingOptions';

export default function Step5Languages({ languages, onChange }) {
  const [customLanguage, setCustomLanguage] = useState('');

  const findEntry = (lang) =>
    languages.find((item) => item.language.toLowerCase() === lang.toLowerCase());

  const toggleLanguage = (lang) => {
    if (lang === 'Other') return;
    if (findEntry(lang)) {
      onChange(languages.filter((item) => item.language.toLowerCase() !== lang.toLowerCase()));
    } else {
      onChange([...languages, { language: lang, proficiency: 'Conversational' }]);
    }
  };

  const updateProficiency = (lang, proficiency) => {
    onChange(
      languages.map((item) =>
        item.language.toLowerCase() === lang.toLowerCase()
          ? { ...item, proficiency }
          : item
      )
    );
  };

  const addCustom = (e) => {
    e.preventDefault();
    const cleaned = customLanguage.trim();
    if (!cleaned) return;
    if (!findEntry(cleaned)) {
      onChange([...languages, { language: cleaned, proficiency: 'Conversational' }]);
    }
    setCustomLanguage('');
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div>
        <h2 style={{ fontSize: '1.4rem' }}>Languages you speak *</h2>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginTop: '0.25rem' }}>
          Select at least one language and set your proficiency level.
        </p>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
          gap: '0.65rem',
        }}
      >
        {LANGUAGE_OPTIONS.filter((l) => l !== 'Other').map((lang) => {
          const selected = Boolean(findEntry(lang));
          return (
            <button
              key={lang}
              type="button"
              onClick={() => toggleLanguage(lang)}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0.8rem 0.95rem',
                borderRadius: 'var(--radius-md)',
                border: selected
                  ? '2px solid var(--color-primary)'
                  : '1px solid var(--color-border-strong)',
                backgroundColor: selected ? 'var(--color-accent)' : 'var(--color-bg-elevated)',
                color: selected ? 'var(--color-primary)' : 'var(--color-text)',
                fontWeight: selected ? 700 : 500,
                cursor: 'pointer',
              }}
            >
              <span>{lang}</span>
              {selected && <Check size={16} />}
            </button>
          );
        })}
      </div>

      <form onSubmit={addCustom} style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
        <input
          type="text"
          className="form-input"
          style={{ flex: 1, minWidth: '210px' }}
          placeholder="Add another language (e.g., German, Japanese)"
          value={customLanguage}
          onChange={(e) => setCustomLanguage(e.target.value)}
        />
        <button type="submit" className="btn btn-outline">
          <Plus size={16} />
          Add language
        </button>
      </form>

      {languages.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          <span className="form-label">Selected languages ({languages.length})</span>
          {languages.map((item) => (
            <div
              key={item.language}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '0.75rem',
                flexWrap: 'wrap',
                padding: '0.75rem 1rem',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
              }}
            >
              <strong style={{ color: 'var(--color-primary)' }}>{item.language}</strong>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <select
                  className="form-input"
                  style={{ width: 'auto', padding: '0.45rem 0.75rem' }}
                  value={item.proficiency}
                  onChange={(e) => updateProficiency(item.language, e.target.value)}
                >
                  {LANGUAGE_PROFICIENCY.map((lvl) => (
                    <option key={lvl} value={lvl}>
                      {lvl}
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  className="btn btn-outline"
                  style={{ padding: '0.4rem 0.6rem' }}
                  onClick={() =>
                    onChange(
                      languages.filter(
                        (l) => l.language.toLowerCase() !== item.language.toLowerCase()
                      )
                    )
                  }
                  aria-label={`Remove ${item.language}`}
                >
                  <X size={14} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
