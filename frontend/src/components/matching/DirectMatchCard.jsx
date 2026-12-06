import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeftRight, ArrowRight, Send } from 'lucide-react';
import CompatibilityScore from './CompatibilityScore';
import MatchExplanation from './MatchExplanation';

export default function DirectMatchCard({
  match,
  currentUserId,
  onRequest,
  requestingId,
}) {
  const partner =
    (match.participants || []).find((p) => p.user_id !== currentUserId) ||
    match.participants?.[0];

  return (
    <motion.article
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="card card-interactive"
      style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
        <h3 style={{ fontSize: '1.12rem' }}>{partner?.full_name || 'Exchange Partner'}</h3>
        <span className={`badge ${match.status === 'active' ? 'badge-success' : 'badge-secondary'}`}>
          {match.status}
        </span>
      </div>

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.6rem',
          flexWrap: 'wrap',
          fontSize: '0.88rem',
        }}
      >
        <span className="badge badge-accent">You teach: {match.offered_skill_name}</span>
        <ArrowLeftRight size={15} color="var(--color-primary)" />
        <span className="badge badge-secondary">You learn: {match.requested_skill_name}</span>
      </div>

      <CompatibilityScore score={match.compatibility_score} breakdown={match.score_breakdown} />
      <MatchExplanation reasons={match.match_explanation} />

      <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', paddingTop: '0.25rem' }}>
        <Link
          to={`/dashboard/skill-exchange/matches/${match.match_id}`}
          className="btn btn-outline"
          style={{ flex: 1, padding: '0.52rem 0.85rem', fontSize: '0.85rem' }}
        >
          View Match
          <ArrowRight size={15} />
        </Link>

        {match.status === 'suggested' && onRequest && (
          <button
            type="button"
            className="btn btn-primary"
            style={{ flex: 1, padding: '0.52rem 0.85rem', fontSize: '0.85rem' }}
            disabled={requestingId === match.match_id}
            onClick={() => onRequest(match.match_id)}
          >
            <Send size={14} />
            {requestingId === match.match_id ? 'Sending...' : 'Send Request'}
          </button>
        )}
      </div>
    </motion.article>
  );
}
