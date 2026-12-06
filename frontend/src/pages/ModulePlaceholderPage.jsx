import { Link } from 'react-router-dom';
import { ArrowLeft, Sparkles } from 'lucide-react';

export default function ModulePlaceholderPage({ title, description }) {
  return (
    <div className="card" style={{ maxWidth: '640px', display: 'flex', flexDirection: 'column', gap: '1rem', padding: '2rem' }}>
      <span className="badge badge-accent" style={{ width: 'fit-content' }}>
        <Sparkles size={14} />
        Upcoming Module
      </span>
      <h1 style={{ fontSize: '1.65rem' }}>{title}</h1>
      <p style={{ color: 'var(--color-text-muted)', fontSize: '0.96rem' }}>
        {description}
      </p>
      <div>
        <Link to="/dashboard" className="btn btn-primary">
          <ArrowLeft size={16} />
          Back to Overview
        </Link>
      </div>
    </div>
  );
}
