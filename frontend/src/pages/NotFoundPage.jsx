import { Link } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';

export default function NotFoundPage() {
  return (
    <div className="container" style={{ maxWidth: '520px', paddingTop: '3rem' }}>
      <div
        className="card"
        style={{
          textAlign: 'center',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: '1rem',
          padding: '2.5rem',
        }}
      >
        <span className="badge badge-secondary">404</span>
        <h1 style={{ fontSize: '1.75rem' }}>Page not found</h1>
        <p style={{ color: 'var(--color-text-muted)' }}>
          The page you are looking for does not exist or has been moved.
        </p>
        <Link to="/" className="btn btn-primary">
          <ArrowLeft size={16} />
          Back to Home
        </Link>
      </div>
    </div>
  );
}
