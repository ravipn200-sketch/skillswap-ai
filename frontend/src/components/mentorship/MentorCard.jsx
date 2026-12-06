import { useState } from 'react';
import { Calendar, Clock, Send } from 'lucide-react';
import { sendMentorshipRequest } from '../../services/mentorshipService';

export default function MentorCard({ mentor, currentUserId, onRequested }) {
  const [skillName, setSkillName] = useState(mentor.skills_mentored?.[0] || '');
  const [message, setMessage] = useState('');
  const [openForm, setOpenForm] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');

  const isMe = mentor.user_id === currentUserId;

  const handleRequest = async (e) => {
    e.preventDefault();
    setError('');
    setSending(true);
    try {
      await sendMentorshipRequest({
        mentor_id: mentor.user_id,
        skill_name: skillName || 'General',
        message,
      });
      setOpenForm(false);
      setMessage('');
      onRequested?.(mentor.full_name);
    } catch (err) {
      setError(err.message || 'Unable to send request.');
    } finally {
      setSending(false);
    }
  };

  return (
    <article className="card card-interactive" style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem' }}>
        <h3 style={{ fontSize: '1.12rem' }}>{mentor.full_name}</h3>
        <span className="badge badge-accent">{mentor.timezone || 'UTC'}</span>
      </div>

      {mentor.biography && (
        <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>{mentor.biography}</p>
      )}

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
        {(mentor.skills_mentored || []).map((s) => (
          <span key={s} className="badge badge-secondary">{s}</span>
        ))}
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.85rem', fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
          <Clock size={13} /> {mentor.preferred_session_duration}
        </span>
        {mentor.available_days?.length > 0 && (
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
            <Calendar size={13} /> {mentor.available_days.join(', ')}
          </span>
        )}
      </div>

      {!isMe && (
        openForm ? (
          <form onSubmit={handleRequest} style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', padding: '0.85rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-bg-elevated)' }}>
            {error && (
              <div style={{ padding: '0.5rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.82rem' }}>
                {error}
              </div>
            )}
            <input type="text" required className="form-input" placeholder="Skill you want mentorship in" value={skillName} onChange={(e) => setSkillName(e.target.value)} />
            <textarea rows={2} className="form-input" placeholder="Introduce your learning goals..." value={message} onChange={(e) => setMessage(e.target.value)} />
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <button type="submit" className="btn btn-primary" disabled={sending} style={{ padding: '0.45rem 0.85rem', fontSize: '0.84rem' }}>
                <Send size={14} /> {sending ? 'Sending...' : 'Send Request'}
              </button>
              <button type="button" className="btn btn-outline" onClick={() => setOpenForm(false)} style={{ padding: '0.45rem 0.85rem', fontSize: '0.84rem' }}>
                Cancel
              </button>
            </div>
          </form>
        ) : (
          <button type="button" className="btn btn-primary" onClick={() => setOpenForm(true)}>
            Request Mentorship
          </button>
        )
      )}
    </article>
  );
}
