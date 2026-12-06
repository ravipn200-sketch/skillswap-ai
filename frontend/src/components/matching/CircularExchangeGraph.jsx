import { ArrowRight } from 'lucide-react';

export default function CircularExchangeGraph({ edges = [] }) {
  if (!edges.length) return null;

  const n = edges.length;
  const cx = 180;
  const cy = 150;
  const radius = 102;

  const nodes = edges.map((edge, idx) => {
    const angle = (2 * Math.PI * idx) / n - Math.PI / 2;
    return {
      id: edge.from_user_id,
      name: edge.from_user_name,
      x: cx + radius * Math.cos(angle),
      y: cy + radius * Math.sin(angle),
    };
  });

  const nodeMap = Object.fromEntries(nodes.map((node) => [node.id, node]));

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      <div
        style={{
          backgroundColor: 'var(--color-bg-elevated)',
          borderRadius: 'var(--radius-md)',
          border: '1px solid var(--color-border)',
          padding: '0.75rem',
          display: 'flex',
          justifyContent: 'center',
        }}
      >
        <svg
          viewBox="0 0 360 300"
          style={{ width: '100%', maxWidth: '360px', height: 'auto' }}
          role="img"
          aria-label="Circular skill exchange directed cycle graph"
        >
          <defs>
            <marker
              id="arrow-head"
              markerWidth="8"
              markerHeight="8"
              refX="6"
              refY="3"
              orient="auto"
            >
              <path d="M0,0 L0,6 L7,3 z" fill="#173F3A" />
            </marker>
          </defs>

          {edges.map((edge, idx) => {
            const from = nodeMap[edge.from_user_id];
            const to = nodeMap[edge.to_user_id];
            if (!from || !to) return null;

            const dx = to.x - from.x;
            const dy = to.y - from.y;
            const dist = Math.hypot(dx, dy) || 1;
            const pad = 26;
            const x1 = from.x + (dx / dist) * pad;
            const y1 = from.y + (dy / dist) * pad;
            const x2 = to.x - (dx / dist) * pad;
            const y2 = to.y - (dy / dist) * pad;
            const mx = (x1 + x2) / 2;
            const my = (y1 + y2) / 2;

            return (
              <g key={`${edge.from_user_id}-${idx}`}>
                <line
                  x1={x1}
                  y1={y1}
                  x2={x2}
                  y2={y2}
                  stroke="#173F3A"
                  strokeWidth="2"
                  markerEnd="url(#arrow-head)"
                />
                <rect
                  x={mx - 36}
                  y={my - 10}
                  width="72"
                  height="18"
                  rx="9"
                  fill="#D9E8C5"
                />
                <text
                  x={mx}
                  y={my + 3}
                  textAnchor="middle"
                  fontSize="9.5"
                  fontWeight="700"
                  fill="#173F3A"
                >
                  {edge.skill_name.slice(0, 12)}
                </text>
              </g>
            );
          })}

          {nodes.map((node) => (
            <g key={node.id}>
              <circle
                cx={node.x}
                cy={node.y}
                r="22"
                fill="#173F3A"
                stroke="#FFFFFF"
                strokeWidth="3"
              />
              <text
                x={node.x}
                y={node.y + 4}
                textAnchor="middle"
                fontSize="10"
                fontWeight="700"
                fill="#FFFFFF"
              >
                {node.name.split(' ')[0].slice(0, 7)}
              </text>
            </g>
          ))}
        </svg>
      </div>

      {/* Readable Accessible Cycle Assignment List */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
        {edges.map((edge, idx) => (
          <div
            key={`${edge.from_user_id}-${edge.to_user_id}-${idx}`}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '0.5rem',
              padding: '0.55rem 0.85rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--color-bg-elevated)',
              border: '1px solid var(--color-border)',
              fontSize: '0.86rem',
            }}
          >
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}>
              <strong>{edge.from_user_name}</strong>
              <ArrowRight size={14} color="var(--color-primary)" />
              <strong>{edge.to_user_name}</strong>
            </span>
            <span className="badge badge-accent">
              Teaches {edge.skill_name} ({edge.teacher_proficiency})
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
