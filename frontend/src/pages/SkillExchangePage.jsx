import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { RefreshCw, Settings, Sparkles } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import {
  discoverCircularExchanges,
  discoverDirectMatches,
  fetchMyExchanges,
  requestDirectMatch,
} from '../services/matchingService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import MatchModeSelector from '../components/matching/MatchModeSelector';
import DirectMatchCard from '../components/matching/DirectMatchCard';
import CircularMatchCard from '../components/matching/CircularMatchCard';
import MyExchanges from '../components/matching/MyExchanges';

export default function SkillExchangePage({ initialMode = 'direct' }) {
  const { user } = useAuth();
  const [mode, setMode] = useState(initialMode);
  const [directMatches, setDirectMatches] = useState([]);
  const [circularExchanges, setCircularExchanges] = useState([]);
  const [alternatives, setAlternatives] = useState(null);
  const [myExchanges, setMyExchanges] = useState({ direct: [], circular: [] });
  const [loading, setLoading] = useState(true);
  const [discovering, setDiscovering] = useState(false);
  const [requestingId, setRequestingId] = useState('');
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  const loadExisting = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchMyExchanges();
      setMyExchanges(data || { direct: [], circular: [] });
      setDirectMatches(data?.direct || []);
      setCircularExchanges(data?.circular || []);
    } catch (err) {
      setError(err.message || 'Unable to load skill exchange data.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadExisting();
  }, [loadExisting]);

  const handleDiscover = async () => {
    setDiscovering(true);
    setError('');
    setAlternatives(null);
    try {
      if (mode === 'direct') {
        const res = await discoverDirectMatches();
        setDirectMatches(res?.matches || []);
        setAlternatives(res?.alternatives || null);
      } else {
        const res = await discoverCircularExchanges({ min_cycle_size: 3, max_cycle_size: 4 });
        setCircularExchanges(res?.exchanges || []);
        setAlternatives(res?.alternatives || null);
      }
      const updatedMine = await fetchMyExchanges();
      setMyExchanges(updatedMine || { direct: [], circular: [] });
    } catch (err) {
      setError(err.message || 'Unable to run discovery.');
    } finally {
      setDiscovering(false);
    }
  };

  const handleRequestDirect = async (matchId) => {
    setRequestingId(matchId);
    try {
      const updated = await requestDirectMatch(matchId);
      setDirectMatches((prev) =>
        prev.map((m) => (m.match_id === matchId ? updated : m))
      );
      setToast('Exchange request sent! Waiting for partner acceptance.');
    } catch (err) {
      setToast(err.message || 'Unable to send request.');
    } finally {
      setRequestingId('');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="card"
        style={{
          backgroundColor: 'var(--color-primary)',
          color: '#FFFFFF',
          padding: '2rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1.1rem',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
          <span className="badge badge-accent">
            <Sparkles size={13} />
            AI Skill Exchange
          </span>
          <Link
            to="/dashboard/skill-exchange/preferences"
            className="btn"
            style={{
              backgroundColor: 'rgba(255, 255, 255, 0.14)',
              color: '#FFFFFF',
              border: '1px solid rgba(255, 255, 255, 0.25)',
              padding: '0.45rem 0.9rem',
              fontSize: '0.84rem',
            }}
          >
            <Settings size={15} />
            Exchange Preferences
          </Link>
        </div>

        <h1 style={{ color: '#FFFFFF', fontSize: 'clamp(1.65rem, 3vw, 2.25rem)' }}>
          Swap Knowledge. Learn Together.
        </h1>
        <p style={{ color: 'rgba(255, 255, 255, 0.86)', maxWidth: '640px' }}>
          Discover 1-on-1 reciprocal skill swaps or multi-person circular exchange loops tailored to
          your proficiency, schedule, and languages.
        </p>

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
          <MatchModeSelector mode={mode} onChange={(m) => setMode(m)} />
          <button
            type="button"
            className="btn btn-secondary"
            disabled={discovering}
            onClick={handleDiscover}
          >
            <RefreshCw size={16} />
            {discovering ? 'Discovering Matches...' : 'Run AI Match Discovery'}
          </button>
        </div>
      </motion.section>

      {toast && (
        <div role="status" style={{ padding: '0.75rem 1rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-success-bg)', color: 'var(--color-success)', fontWeight: 600 }}>
          {toast}
        </div>
      )}

      {error && <ErrorState title="Discovery error" message={error} onRetry={loadExisting} />}

      {loading ? (
        <LoadingState message="Loading your skill exchange recommendations..." />
      ) : mode === 'direct' ? (
        directMatches.length === 0 ? (
          <EmptyState
            title="No direct reciprocal matches found yet"
            description="Run AI Match Discovery or add both a teaching skill and a learning goal in your profile."
            action={
              <button type="button" className="btn btn-primary" onClick={handleDiscover} disabled={discovering}>
                Run Match Discovery
              </button>
            }
          />
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.25rem' }}>
            {directMatches.map((m) => (
              <DirectMatchCard
                key={m.match_id}
                match={m}
                currentUserId={user?.id}
                onRequest={handleRequestDirect}
                requestingId={requestingId}
              />
            ))}
          </div>
        )
      ) : circularExchanges.length === 0 ? (
        <EmptyState
          title="No circular exchange cycles detected yet"
          description="Circular cycles form when 3+ learners create a closed teaching loop. Run discovery or update your skills."
          action={
            <button type="button" className="btn btn-primary" onClick={handleDiscover} disabled={discovering}>
              Detect Circular Cycles
            </button>
          }
        />
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
          {circularExchanges.map((ex) => (
            <CircularMatchCard key={ex.exchange_id} exchange={ex} />
          ))}
        </div>
      )}

      {/* Mode C: AI-Assisted Alternative Suggestions */}
      {alternatives && (
        <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', backgroundColor: 'var(--color-bg-elevated)' }}>
          <h2 style={{ fontSize: '1.25rem' }}>AI-Assisted Alternatives &amp; Profile Tips</h2>

          {alternatives.missing_requirements?.length > 0 && (
            <div>
              <strong style={{ fontSize: '0.9rem', color: 'var(--color-primary)' }}>Why no exact match was found:</strong>
              <ul style={{ margin: '0.35rem 0 0', paddingLeft: '1.15rem', fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
                {alternatives.missing_requirements.map((item, i) => <li key={i}>{item}</li>)}
              </ul>
            </div>
          )}

          {alternatives.profile_improvements?.length > 0 && (
            <div>
              <strong style={{ fontSize: '0.9rem', color: 'var(--color-primary)' }}>Recommended improvements:</strong>
              <ul style={{ margin: '0.35rem 0 0', paddingLeft: '1.15rem', fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
                {alternatives.profile_improvements.map((item, i) => <li key={i}>{item}</li>)}
              </ul>
            </div>
          )}

          {alternatives.related_skills?.length > 0 && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem', alignItems: 'center' }}>
              <strong style={{ fontSize: '0.88rem' }}>Related skills:</strong>
              {alternatives.related_skills.map((s) => (
                <Link key={s.skill_id} to={`/dashboard/explore/${s.skill_id}`} className="badge badge-accent">
                  {s.name}
                </Link>
              ))}
            </div>
          )}

          {alternatives.recommended_courses?.length > 0 && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem', alignItems: 'center' }}>
              <strong style={{ fontSize: '0.88rem' }}>Courses you can start independently:</strong>
              {alternatives.recommended_courses.map((c) => (
                <Link key={c.course_id} to={`/dashboard/courses/${c.course_id}`} className="badge badge-secondary">
                  {c.title}
                </Link>
              ))}
            </div>
          )}
        </section>
      )}

      <MyExchanges direct={myExchanges.direct} circular={myExchanges.circular} />
    </div>
  );
}
