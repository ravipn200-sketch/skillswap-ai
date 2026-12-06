import { Check } from 'lucide-react';

const STEPS = [
  'Personal Profile',
  'Interests',
  'Can Teach',
  'Want to Learn',
  'Languages',
  'Availability',
  'Preferences',
];

export default function OnboardingProgress({ currentStep, highestStep, onStepSelect }) {
  const percent = Math.round((currentStep / STEPS.length) * 100);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.88rem' }}>
        <span style={{ fontWeight: 700, color: 'var(--color-primary)' }}>
          Step {currentStep} of {STEPS.length}: {STEPS[currentStep - 1]}
        </span>
        <span style={{ color: 'var(--color-text-muted)', fontWeight: 600 }}>{percent}%</span>
      </div>

      <div
        style={{
          height: '8px',
          borderRadius: 'var(--radius-pill)',
          backgroundColor: 'var(--color-border)',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            height: '100%',
            width: `${percent}%`,
            backgroundColor: 'var(--color-primary)',
            transition: 'width 280ms cubic-bezier(0.2, 0.8, 0.2, 1)',
          }}
        />
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(105px, 1fr))',
          gap: '0.5rem',
        }}
      >
        {STEPS.map((label, idx) => {
          const stepNum = idx + 1;
          const isCurrent = stepNum === currentStep;
          const isCompleted = stepNum < currentStep || stepNum <= highestStep;
          const canJump = stepNum <= highestStep || stepNum < currentStep;

          return (
            <button
              key={label}
              type="button"
              disabled={!canJump}
              onClick={() => canJump && onStepSelect(stepNum)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.4rem',
                padding: '0.45rem 0.65rem',
                borderRadius: 'var(--radius-sm)',
                border: isCurrent
                  ? '1.5px solid var(--color-primary)'
                  : '1px solid var(--color-border)',
                backgroundColor: isCurrent
                  ? 'var(--color-accent)'
                  : isCompleted
                    ? 'var(--color-surface)'
                    : 'var(--color-bg-elevated)',
                color: isCurrent || isCompleted ? 'var(--color-primary)' : 'var(--color-text-muted)',
                fontSize: '0.78rem',
                fontWeight: isCurrent ? 700 : 500,
                cursor: canJump ? 'pointer' : 'default',
                textAlign: 'left',
              }}
            >
              <span
                style={{
                  width: '18px',
                  height: '18px',
                  borderRadius: '50%',
                  backgroundColor: isCurrent
                    ? 'var(--color-primary)'
                    : isCompleted
                      ? 'var(--color-success-bg)'
                      : 'var(--color-border)',
                  color: isCurrent
                    ? '#FFFFFF'
                    : isCompleted
                      ? 'var(--color-success)'
                      : 'var(--color-text-muted)',
                  display: 'grid',
                  placeItems: 'center',
                  fontSize: '0.7rem',
                  fontWeight: 700,
                  flexShrink: 0,
                }}
              >
                {stepNum < currentStep ? <Check size={11} /> : stepNum}
              </span>
              <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {label}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
