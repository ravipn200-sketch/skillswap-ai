import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Flag, XCircle } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import {
  cancelOrReportExchange,
  fetchExchangeDetail,
  fetchExchangeSessions,
  respondCircularExchange,
  respondDirectMatch,
} from '../services/matchingService';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';
import CompatibilityScore from '../components/matching/CompatibilityScore';
import MatchExplanation from '../components/matching/MatchExplanation';
import CircularExchangeGraph from '../components/matching/CircularExchangeGraph';
import ExchangeAcceptancePanel from '../components/matching/ExchangeAcceptancePanel';
import ExchangeSessionScheduler from '../components/matching/ExchangeSessionScheduler';

export default function MatchDetailPage() {
  const { matchId, exchangeId } = useParams();
  const targetId = matchId || exchangeId;
  const { user } = useAuth();

  const [detail, setDetail] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [det, sess] = await Promise.all([
        fetchExchangeDetail(targetId),
        fetchExchangeSessions(targetId).catch(() => []),
      ]);
      setDetail(det);
      setSessions(sess || []);
    } catch (err) {
      setError(err.message || 'Unable to load exchange details.');
    } finally {
      setLoading(false);
    }
  }, [targetId]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleRespond = async (decision) => {
    if (!detail) return;
    setBusy(true);
    try {
      const updated =
        detail.kind === 'direct'
          ? await respondDirectMatch(targetId, decision)
          : await respondCircularExchange(targetId, decision);
      setDetail({ ...detail, item: updated });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleCancelOrReport = async (action) => {
    setBusy(true);
    try {
      const updated = await cancelOrReportExchange(targetId, action, 'Updated by participant');
      setDetail((prev) => ({ ...prev, item: updated }));
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <LoadingState message="Loading exchange details..." />;
  if (error) return <ErrorState title="Exchange unavailable" message={error} onRetry={loadAll} />;
  if (!detail?.item) return null;

  const { kind, item } = detail;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
        <Link to="/dashboard/skill-exchange" className="btn btn-outline" style={{ padding: '0.45rem 0.9rem', fontSize: '0.86rem' }}>
          <ArrowLeft size={16} />
          Back to Skill Exchange
        </Link>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button type="button" className="btn btn-outline" disabled={busy} onClick={() => handleCancelOrReport('cancel')} style={{ padding: '0.45rem 0.8rem', fontSize: '0.82rem' }}>
            <XCircle size={14} />
            Cancel
          </button>
          <button type="button" className="btn btn-outline" disabled={busy} onClick={() => handleCancelOrReport('report')} style={{ padding: '0.45rem 0.8rem', fontSize: '0.82rem' }}>
            <Flag size={14} />
            Report
          </button>
        </div>
      </div>

      <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.1rem', padding: '1.75rem' }}>
        <h1 style={{ fontSize: '1.65rem' }}>
          {kind === 'direct'
            ? `Direct Swap: ${item.offered_skill_name} ⇄ ${item.requested_skill_name}`
            : `${item.participant_ids?.length}-Person Circular Skill Exchange`}
        </h1>

        <CompatibilityScore score={item.compatibility_score} breakdown={item.score_breakdown} />
        <MatchExplanation reasons={item.match_explanation} />

        {kind === 'circular' && <CircularExchangeGraph edges={item.cycle_edges || []} />}
      </section>

      <ExchangeAcceptancePanel
        participants={item.participants || []}
        acceptanceStatus={item.acceptance_status || {}}
        currentUserId={user?.id}
        status={item.status}
        busy={busy}
        onRespond={handleRespond}
      />

      <ExchangeSessionScheduler
        exchangeId={targetId}
        isActive={item.status === 'active'}
        sessions={sessions}
        onSessionAdded={(s) => setSessions((prev) => [...prev, s])}
      />
    </div>
  );
}
