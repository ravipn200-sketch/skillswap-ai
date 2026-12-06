import { useMemo } from 'react';
import { Check } from 'lucide-react';
import {
  DAYS_OF_WEEK,
  SESSION_DURATIONS,
  TIME_SLOTS,
  getCommonTimezones,
} from '../../utils/onboardingOptions';

export default function Step6Availability({ availability, onChange }) {
  const timezones = useMemo(() => getCommonTimezones(), []);

  const toggleDay = (day) => {
    const current = availability.days || [];
    const next = current.includes(day)
      ? current.filter((d) => d !== day)
      : [...current, day];
    onChange({ ...availability, days: next });
  };

  const toggleSlot = (slot) => {
    const current = availability.time_slots || [];
    const next = current.includes(slot)
      ? current.filter((s) => s !== slot)
      : [...current, slot];
    onChange({ ...availability, time_slots: next });
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div>
        <h2 style={{ fontSize: '1.4rem' }}>Your learning availability</h2>
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.95rem', marginTop: '0.25rem' }}>
          Choose the days, time slots, and timezone that work best for your schedule.
        </p>
      </div>

      <div className="form-field">
        <span className="form-label">Available days *</span>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.55rem' }}>
          {DAYS_OF_WEEK.map((day) => {
            const selected = (availability.days || []).includes(day);
            return (
              <button
                key={day}
                type="button"
                onClick={() => toggleDay(day)}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '0.4rem',
                  padding: '0.55rem 0.9rem',
                  borderRadius: 'var(--radius-pill)',
                  border: selected
                    ? '2px solid var(--color-primary)'
                    : '1px solid var(--color-border-strong)',
                  backgroundColor: selected ? 'var(--color-accent)' : 'var(--color-bg-elevated)',
                  color: selected ? 'var(--color-primary)' : 'var(--color-text)',
                  fontWeight: selected ? 700 : 500,
                  cursor: 'pointer',
                }}
              >
                {selected && <Check size={14} />}
                {day}
              </button>
            );
          })}
        </div>
      </div>

      <div className="form-field">
        <span className="form-label">Preferred time slots</span>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.55rem' }}>
          {TIME_SLOTS.map((slot) => {
            const selected = (availability.time_slots || []).includes(slot);
            return (
              <button
                key={slot}
                type="button"
                onClick={() => toggleSlot(slot)}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '0.4rem',
                  padding: '0.55rem 0.9rem',
                  borderRadius: 'var(--radius-sm)',
                  border: selected
                    ? '2px solid var(--color-primary)'
                    : '1px solid var(--color-border-strong)',
                  backgroundColor: selected ? 'var(--color-accent)' : 'var(--color-bg-elevated)',
                  color: selected ? 'var(--color-primary)' : 'var(--color-text)',
                  fontWeight: selected ? 700 : 500,
                  cursor: 'pointer',
                  fontSize: '0.88rem',
                }}
              >
                {selected && <Check size={14} />}
                {slot}
              </button>
            );
          })}
        </div>
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))',
          gap: '1rem',
        }}
      >
        <div className="form-field">
          <label htmlFor="avail-tz" className="form-label">
            Time zone *
          </label>
          <select
            id="avail-tz"
            className="form-input"
            value={availability.timezone || 'UTC'}
            onChange={(e) => onChange({ ...availability, timezone: e.target.value })}
          >
            {timezones.map((tz) => (
              <option key={tz} value={tz}>
                {tz}
              </option>
            ))}
          </select>
        </div>

        <div className="form-field">
          <label htmlFor="avail-hours" className="form-label">
            Weekly learning hours
          </label>
          <input
            id="avail-hours"
            type="number"
            min={1}
            max={80}
            className="form-input"
            value={availability.weekly_hours ?? 5}
            onChange={(e) =>
              onChange({
                ...availability,
                weekly_hours: Math.max(1, Math.min(80, Number(e.target.value) || 1)),
              })
            }
          />
        </div>

        <div className="form-field">
          <label htmlFor="avail-duration" className="form-label">
            Preferred session duration
          </label>
          <select
            id="avail-duration"
            className="form-input"
            value={availability.session_duration || '60 minutes'}
            onChange={(e) => onChange({ ...availability, session_duration: e.target.value })}
          >
            {SESSION_DURATIONS.map((dur) => (
              <option key={dur} value={dur}>
                {dur}
              </option>
            ))}
          </select>
        </div>
      </div>
    </div>
  );
}
