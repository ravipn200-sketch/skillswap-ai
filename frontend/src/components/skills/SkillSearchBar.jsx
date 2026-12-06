import { useEffect, useRef, useState } from 'react';
import { Search, X } from 'lucide-react';
import { searchSkills } from '../../services/skillService';

const POPULAR_CHIPS = [
  'Python',
  'Design',
  'Artificial Intelligence',
  'Digital Marketing',
  'Guitar',
  'Kannada',
  'Cooking',
  'Public Speaking',
];

export default function SkillSearchBar({ value, onChange, onSelectSkill }) {
  const [suggestions, setSuggestions] = useState([]);
  const [open, setOpen] = useState(false);
  const wrapRef = useRef(null);

  useEffect(() => {
    const handleOutside = (e) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, []);

  useEffect(() => {
    const q = value.trim();
    if (q.length < 2) {
      setSuggestions([]);
      return undefined;
    }

    const timer = setTimeout(async () => {
      try {
        const res = await searchSkills({ q, limit: 5 });
        setSuggestions(res?.items || []);
        setOpen(true);
      } catch {
        setSuggestions([]);
      }
    }, 220);

    return () => clearTimeout(timer);
  }, [value]);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
      <div className="explore-search-box" ref={wrapRef}>
        <Search
          size={19}
          style={{
            position: 'absolute',
            left: '1.05rem',
            top: '50%',
            transform: 'translateY(-50%)',
            color: 'var(--color-text-muted)',
          }}
        />
        <input
          type="search"
          className="explore-search-input"
          placeholder="Search any skill (e.g., Python, design, guitar, cooking, Kannada)..."
          aria-label="Search universal skill catalog"
          value={value}
          onFocus={() => suggestions.length > 0 && setOpen(true)}
          onChange={(e) => onChange(e.target.value)}
        />
        {value && (
          <button
            type="button"
            onClick={() => {
              onChange('');
              setSuggestions([]);
              setOpen(false);
            }}
            aria-label="Clear search"
            style={{
              position: 'absolute',
              right: '0.9rem',
              top: '50%',
              transform: 'translateY(-50%)',
              background: 'none',
              border: 'none',
              cursor: 'pointer',
              color: 'var(--color-text-muted)',
              display: 'grid',
              placeItems: 'center',
            }}
          >
            <X size={18} />
          </button>
        )}

        {open && suggestions.length > 0 && (
          <div className="explore-suggestions" role="listbox">
            {suggestions.map((item) => (
              <button
                key={item.skill_id}
                type="button"
                className="explore-suggestion-item"
                onClick={() => {
                  setOpen(false);
                  onSelectSkill(item.skill_id);
                }}
              >
                <span style={{ fontWeight: 600, color: 'var(--color-primary)' }}>
                  {item.name}
                </span>
                <span className="badge badge-accent">{item.category}</span>
              </button>
            ))}
          </div>
        )}
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '0.45rem' }}>
        <span style={{ fontSize: '0.82rem', color: 'rgba(255, 255, 255, 0.8)' }}>
          Popular:
        </span>
        {POPULAR_CHIPS.map((chip) => (
          <button
            key={chip}
            type="button"
            onClick={() => onChange(chip)}
            className="badge"
            style={{
              backgroundColor: 'rgba(255, 255, 255, 0.14)',
              color: '#FFFFFF',
              border: '1px solid rgba(255, 255, 255, 0.22)',
              cursor: 'pointer',
            }}
          >
            {chip}
          </button>
        ))}
      </div>
    </div>
  );
}
