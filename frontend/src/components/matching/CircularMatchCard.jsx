import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Users } from 'lucide-react';
import CompatibilityScore from './CompatibilityScore';
import CircularExchangeGraph from './CircularExchangeGraph';

export default function CircularMatchCard({ exchange }) {
  return (
    <motion.article
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="card card-interactive"
      style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Users size={18} color="var(--color-primary)" />
          <h3 style={{ fontSize: '1.1rem' }}>
            {exchange.participant_ids?.length || 3}-Person Skill Cycle
          </h3>
        </div>
        <span className={`badge ${exchange.status === 'active' ? 'badge-success' : 'badge-secondary'}`}>
          {exchange.status}
        </span>
      </div>

      <CompatibilityScore
        score={exchange.compatibility_score}
        breakdown={exchange.score_breakdown}
      />

      <CircularExchangeGraph edges={exchange.cycle_edges || []} />

      <Link
        to={`/dashboard/skill-exchange/groups/${exchange.exchange_id}`}
        className="btn btn-primary"
        style={{ width: '100%' }}
      >
        Open Group &amp; Respond
        <ArrowRight size={15} />
      </Link>
    </motion.article>
  );
}
