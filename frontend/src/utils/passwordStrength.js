export function evaluatePasswordStrength(password) {
  const checks = {
    length: password.length >= 8,
    upper: /[A-Z]/.test(password),
    lower: /[a-z]/.test(password),
    digit: /\d/.test(password),
    special: /[^A-Za-z0-9]/.test(password),
  };

  const score = Object.values(checks).filter(Boolean).length;

  let label = 'Too weak';
  let color = 'var(--color-danger)';
  if (score === 5) {
    label = 'Strong';
    color = 'var(--color-success)';
  } else if (score >= 3) {
    label = 'Moderate';
    color = 'var(--color-warning)';
  }

  return {
    checks,
    score,
    isStrong: score === 5,
    label,
    color,
  };
}
