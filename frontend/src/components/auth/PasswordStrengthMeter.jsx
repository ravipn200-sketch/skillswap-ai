import { Check, X } from 'lucide-react';
import { evaluatePasswordStrength } from '../../utils/passwordStrength';

const RULES = [
  { key: 'length', label: 'At least 8 characters' },
  { key: 'upper', label: 'Uppercase letter (A-Z)' },
  { key: 'lower', label: 'Lowercase letter (a-z)' },
  { key: 'digit', label: 'Number (0-9)' },
  { key: 'special', label: 'Special character (!@#$...)' },
];

export default function PasswordStrengthMeter({ password }) {
  if (!password) return null;

  const { checks, score, label, color } = evaluatePasswordStrength(password);
  const percent = (score / 5) * 100;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem', marginTop: '0.2rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.82rem' }}>
        <span style={{ color: 'var(--color-text-muted)' }}>Password strength</span>
        <span style={{ fontWeight: 600, color }}>{label}</span>
      </div>

      <div
        style={{
          height: '6px',
          borderRadius: 'var(--radius-pill)',
          backgroundColor: 'var(--color-border)',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            height: '100%',
            width: `${percent}%`,
            backgroundColor: color,
            transition: 'width 200ms ease, background-color 200ms ease',
          }}
        />
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
          gap: '0.3rem 0.75rem',
          fontSize: '0.78rem',
        }}
      >
        {RULES.map((rule) => {
          const passed = checks[rule.key];
          return (
            <div
              key={rule.key}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.35rem',
                color: passed ? 'var(--color-success)' : 'var(--color-text-muted)',
              }}
            >
              {passed ? <Check size={13} /> : <X size={13} />}
              <span>{rule.label}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
