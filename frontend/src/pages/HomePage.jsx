import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ArrowRight,
  BookOpen,
  Bot,
  CheckCircle2,
  Compass,
  RefreshCw,
  Users,
} from 'lucide-react';
import HeroIllustration from '../assets/HeroIllustration';
import { useHealthCheck } from '../hooks/useHealthCheck';
import { useAuth } from '../hooks/useAuth';

const PILLARS = [
  {
    icon: RefreshCw,
    title: 'Peer Skill Exchange',
    description: 'Trade what you know for what you want to master with verified community learners.',
    badge: 'Exchange',
  },
  {
    icon: Users,
    title: '1-on-1 Mentorship',
    description: 'Book structured guidance sessions with experienced mentors across technical and creative fields.',
    badge: 'Mentors',
  },
  {
    icon: BookOpen,
    title: 'Curated Courses',
    description: 'Enroll in modular, project-driven courses designed for steady, measurable progress.',
    badge: 'Courses',
  },
  {
    icon: Bot,
    title: 'Personalized AI Tutor',
    description: 'Receive adaptive study plans, concept breakdowns, and feedback tailored to your goals.',
    badge: 'AI Assistant',
  },
];

export default function HomePage() {
  const { isAuthenticated } = useAuth();
  const { health, loading, error, refresh } = useHealthCheck();

  return (
    <div className="container" style={{ display: 'flex', flexDirection: 'column', gap: '3.5rem' }}>
      {/* Hero Section */}
      <section
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          alignItems: 'center',
          gap: '2.5rem',
          paddingTop: '1rem',
        }}
      >
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45 }}
          style={{ display: 'flex', flexDirection: 'column', gap: '1.35rem' }}
        >
          <span className="badge badge-accent" style={{ width: 'fit-content' }}>
            <Compass size={15} />
            Universal Learning &amp; Knowledge Exchange
          </span>

          <h1 style={{ fontSize: 'clamp(2.1rem, 4vw, 3.2rem)', fontWeight: 800 }}>
            Learn any skill. Teach what you love. Grow with AI.
          </h1>

          <p style={{ fontSize: '1.08rem', color: 'var(--color-text-muted)', maxWidth: '540px' }}>
            SkillSwap AI connects curious learners, generous mentors, structured courses, and
            personalized AI guidance in one calm, focused workspace.
          </p>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.9rem', paddingTop: '0.25rem' }}>
            <Link to={isAuthenticated ? '/dashboard' : '/register'} className="btn btn-primary">
              {isAuthenticated ? 'Open Workspace' : 'Create Free Account'}
              <ArrowRight size={17} />
            </Link>
            <Link to="/login" className="btn btn-outline">
              Sign in
            </Link>
          </div>

          {/* Live Backend Connectivity Pill */}
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.65rem',
              padding: '0.55rem 0.95rem',
              borderRadius: 'var(--radius-pill)',
              backgroundColor: 'var(--color-surface)',
              border: '1px solid var(--color-border)',
              width: 'fit-content',
              fontSize: '0.85rem',
            }}
          >
            {loading ? (
              <span style={{ color: 'var(--color-text-muted)' }}>Checking API status...</span>
            ) : error ? (
              <>
                <span className="badge badge-danger">API Offline</span>
                <span style={{ color: 'var(--color-text-muted)' }}>{error}</span>
                <button
                  type="button"
                  onClick={refresh}
                  style={{
                    background: 'none',
                    border: 'none',
                    color: 'var(--color-primary)',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  Retry
                </button>
              </>
            ) : (
              <>
                <CheckCircle2 size={16} color="var(--color-success)" />
                <span>
                  API: <strong>{health?.status}</strong>
                </span>
                <span
                  className={`badge ${
                    health?.database === 'connected' ? 'badge-success' : 'badge-warning'
                  }`}
                >
                  MongoDB: {health?.database}
                </span>
              </>
            )}
          </div>
        </motion.div>

        <HeroIllustration />
      </section>

      {/* Core Platform Pillars */}
      <section style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
          <h2 style={{ fontSize: '1.65rem' }}>Platform Foundation</h2>
          <p style={{ color: 'var(--color-text-muted)' }}>
            Core pillars ready for modular expansion across the SkillSwap AI ecosystem.
          </p>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {PILLARS.map((pillar, idx) => {
            const Icon = pillar.icon;
            return (
              <motion.article
                key={pillar.title}
                initial={{ opacity: 0, y: 14 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.35, delay: idx * 0.06 }}
                className="card card-interactive"
                style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}
              >
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <div
                    style={{
                      width: '42px',
                      height: '42px',
                      borderRadius: '12px',
                      backgroundColor: 'var(--color-primary-soft)',
                      color: 'var(--color-primary)',
                      display: 'grid',
                      placeItems: 'center',
                    }}
                  >
                    <Icon size={20} />
                  </div>
                  <span className="badge badge-secondary">{pillar.badge}</span>
                </div>
                <h3 style={{ fontSize: '1.12rem' }}>{pillar.title}</h3>
                <p style={{ fontSize: '0.94rem', color: 'var(--color-text-muted)' }}>
                  {pillar.description}
                </p>
              </motion.article>
            );
          })}
        </div>
      </section>
    </div>
  );
}
