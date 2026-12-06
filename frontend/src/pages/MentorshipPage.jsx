import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Calendar, CheckCircle2, Search, Users, XCircle } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import {
  fetchMentors,
  fetchMentorshipRelationships,
  fetchMentorshipRequests,
  fetchMyMentorProfile,
  respondMentorshipRequest,
  updateMyMentorProfile,
} from '../services/mentorshipService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import MentorCard from '../components/mentorship/MentorCard';

export default function MentorshipPage() {
  const { user } = useAuth();
  const [skillFilter, setSkillFilter] = useState('');
  const [mentors, setMentors] = useState([]);
  const [myProfile, setMyProfile] = useState(null);
  const [requests, setRequests] = useState([]);
  const [relationships, setRelationships] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [mList, mProf, reqs, rels] = await Promise.all([
        fetchMentors(skillFilter ? { skill: skillFilter } : {}),
        fetchMyMentorProfile(),
        fetchMentorshipRequests(),
        fetchMentorshipRelationships(),
      ]);
      setMentors(mList || []);
      setMyProfile(mProf);
      setRequests(reqs || []);
      setRelationships(rels || []);
    } catch (err) {
      setError(err.message || 'Unable to load mentorship hub.');
    } finally {
      setLoading(false);
    }
  }, [skillFilter]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleToggleMentor = async () => {
    if (!myProfile) return;
    const updated = await updateMyMentorProfile({ is_active: !myProfile.is_active });
    setMyProfile(updated);
    setToast(updated.is_active ? 'You are now listed as an active mentor.' : 'Mentor listing paused.');
    loadAll();
  };

  const handleRespond = async (requestId, decision) => {
    await respondMentorshipRequest(requestId, decision);
    loadAll();
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
      <section className="card" style={{ backgroundColor: 'var(--color-primary)', color: '#FFFFFF', padding: '2rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
          <span className="badge badge-accent">
            <Users size={13} /> Mentorship Hub
          </span>
          <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
            <Link to="/dashboard/sessions" className="btn btn-outline" style={{ backgroundColor: 'rgba(255,255,255,0.14)', color: '#FFFFFF', borderColor: 'rgba(255,255,255,0.25)' }}>
              <Calendar size={15} /> My Sessions
            </Link>
            {myProfile && (
              <button type="button" className="btn btn-secondary" onClick={handleToggleMentor}>
                {myProfile.is_active ? 'Pause Mentor Profile' : 'Become a Mentor'}
              </button>
            )}
          </div>
        </div>

        <h1 style={{ color: '#FFFFFF', fontSize: 'clamp(1.65rem, 3vw, 2.2rem)' }}>
          Connect with Experienced Mentors
        </h1>

        <div style={{ position: 'relative', maxWidth: '520px' }}>
          <Search size={17} style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--color-text-muted)' }} />
          <input
            type="search"
            className="form-input"
            style={{ paddingLeft: '2.6rem', borderRadius: 'var(--radius-pill)', backgroundColor: '#FFFFFF' }}
            placeholder="Filter mentors by skill (e.g., Python, Design, Guitar)..."
            value={skillFilter}
            onChange={(e) => setSkillFilter(e.target.value)}
          />
        </div>
      </section>

      {toast && (
        <div role="status" style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-success-bg)', color: 'var(--color-success)', fontWeight: 600 }}>
          {toast}
        </div>
      )}

      {loading ? (
        <LoadingState message="Loading mentors..." />
      ) : error ? (
        <ErrorState title="Mentorship unavailable" message={error} onRetry={loadAll} />
      ) : (
        <>
          {mentors.length === 0 ? (
            <EmptyState
              title="No active mentors match this filter"
              description="Try clearing your search or activate your own mentor profile above to help peers."
            />
          ) : (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.25rem' }}>
              {mentors.map((mentor) => (
                <MentorCard
                  key={mentor.user_id}
                  mentor={mentor}
                  currentUserId={user?.id}
                  onRequested={(name) => setToast(`Mentorship request sent to ${name}!`)}
                />
              ))}
            </div>
          )}

          {requests.length > 0 && (
            <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
              <h2 style={{ fontSize: '1.2rem' }}>Mentorship Requests</h2>
              {requests.map((r) => (
                <div key={r.request_id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.6rem', padding: '0.8rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-bg-elevated)' }}>
                  <div>
                    <strong>{r.learner_name}</strong> &bull; {r.skill_name}
                    {r.message && <div style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)' }}>{r.message}</div>}
                  </div>
                  <div style={{ display: 'flex', gap: '0.45rem', alignItems: 'center' }}>
                    <span className="badge badge-secondary">{r.status}</span>
                    {r.mentor_id === user?.id && r.status === 'pending' && (
                      <>
                        <button type="button" className="btn btn-primary" style={{ padding: '0.35rem 0.7rem', fontSize: '0.8rem' }} onClick={() => handleRespond(r.request_id, 'accept')}>
                          <CheckCircle2 size={14} /> Accept
                        </button>
                        <button type="button" className="btn btn-outline" style={{ padding: '0.35rem 0.7rem', fontSize: '0.8rem' }} onClick={() => handleRespond(r.request_id, 'reject')}>
                          <XCircle size={14} /> Decline
                        </button>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </section>
          )}

          {relationships.length > 0 && (
            <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              <h2 style={{ fontSize: '1.2rem' }}>Active Mentorship Connections</h2>
              {relationships.map((rel) => (
                <div key={rel.relationship_id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem', padding: '0.8rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-bg-elevated)' }}>
                  <span><strong>{rel.mentor_name}</strong> mentoring <strong>{rel.learner_name}</strong> ({rel.skill_name})</span>
                  <Link to="/dashboard/messages" className="btn btn-outline" style={{ padding: '0.35rem 0.75rem', fontSize: '0.82rem' }}>
                    Message
                  </Link>
                </div>
              ))}
            </section>
          )}
        </>
      )}
    </div>
  );
}
