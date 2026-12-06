import { RefreshCw, Users } from 'lucide-react';

export default function MatchModeSelector({ mode, onChange }) {
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
      <button
        type="button"
        className={`btn ${mode === 'direct' ? 'btn-primary' : 'btn-outline'}`}
        onClick={() => onChange('direct')}
      >
        <RefreshCw size={16} />
        Direct 1-on-1 Swap
      </button>
      <button
        type="button"
        className={`btn ${mode === 'circular' ? 'btn-primary' : 'btn-outline'}`}
        onClick={() => onChange('circular')}
      >
        <Users size={16} />
        Circular Group Exchange (3–6)
      </button>
    </div>
  );
}
