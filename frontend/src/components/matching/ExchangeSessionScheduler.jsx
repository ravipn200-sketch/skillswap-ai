import { useState } from 'react';
import { Calendar, Clock, Plus } from 'lucide-react';
import { scheduleExchangeSession } from '../../services/matchingService';

export default function ExchangeSessionScheduler({
  exchangeId,
  isActive,
  sessions = [],
  onSessionAdded,
}) {
  const [title, setTitle] = useState('');
  const [dateLabel, setDateLabel] = useState('');
  const [timeLabel, setTimeLabel] = useState('');
  const [notes, setNotes] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  const handleCreate = async (e) => {
    e.preventDefault();
    setError('');
    setSaving(true);
    try {
      const created = await scheduleExchangeSession(exchangeId, {
        title,
        date_label: dateLabel,
        time_label: timeLabel,
        notes,
      });
      onSessionAdded(created);
      setTitle('');
      setDateLabel('');
      setTimeLabel('');
      setNotes('');
    } catch (err) {
      setError(err.message || 'Unable to schedule session.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <Calendar size={19} color="var(--color-primary)" />
        <h2 style={{ fontSize: '1.2rem' }}>Exchange Sessions</h2>
      </div>

      {!isActive ? (
        <p style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
          Session scheduling unlocks once all required participants accept this exchange.
        </p>
      ) : (
        <form onSubmit={handleCreate} style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', padding: '1rem', borderRadius: 'var(--radius-md)', backgroundColor: 'var(--color-bg-elevated)' }}>
          {error && (
            <div style={{ padding: '0.65rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.85rem' }}>
              {error}
            </div>
          )}
          <input type="text" required className="form-input" placeholder="Session topic (e.g., Figma Auto Layout Workshop)" value={title} onChange={(e) => setTitle(e.target.value)} />
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: '0.75rem' }}>
            <input type="text" required className="form-input" placeholder="Date (e.g., Dec 12, 2026)" value={dateLabel} onChange={(e) => setDateLabel(e.target.value)} />
            <input type="text" required className="form-input" placeholder="Time (e.g., 6:00 PM IST)" value={timeLabel} onChange={(e) => setTimeLabel(e.target.value)} />
          </div>
          <input type="text" className="form-input" placeholder="Agenda or meeting notes (optional)" value={notes} onChange={(e) => setNotes(e.target.value)} />
          <button type="submit" className="btn btn-primary" disabled={saving} style={{ width: 'fit-content' }}>
            <Plus size={15} />
            {saving ? 'Scheduling...' : 'Schedule Session'}
          </button>
        </form>
      )}

      {sessions.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          {sessions.map((s) => (
            <div key={s.session_id} style={{ padding: '0.8rem 1rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-bg-elevated)', border: '1px solid var(--color-border)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <strong style={{ color: 'var(--color-primary)' }}>{s.title}</strong>
                <span className="badge badge-success">{s.status}</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.82rem', color: 'var(--color-text-muted)', marginTop: '0.25rem' }}>
                <Clock size={13} />
                <span>{s.date_label} &bull; {s.time_label}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
