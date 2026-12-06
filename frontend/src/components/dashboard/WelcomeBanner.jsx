import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Compass, Sparkles } from 'lucide-react';

export default function WelcomeBanner({ fullName, profileCompletion = 0 }) {
  const firstName = (fullName || 'Learner').split(' ')[0];

  return (
    <motion.section
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      className="card"
      style={{
        backgroundColor: 'var(--color-primary)',
        color: '#FFFFFF',
        display: 'flex',
        flexWrap: 'wrap',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '1.5rem',
        padding: '1.75rem 2rem',
      }}
    >
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', maxWidth: '620px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
          <span className="badge badge-accent">
            <Sparkles size={13} />
            Student Dashboard
          </span>
          <span
            className="badge"
            style={{
              backgroundColor: 'rgba(255, 255, 255, 0.14)',
              color: '#FFFFFF',
            }}
          >
            Profile {profileCompletion}% complete
          </span>
        </div>

        <h1 style={{ color: '#FFFFFF', fontSize: 'clamp(1.5rem, 2.5vw, 2rem)' }}>
          Welcome back, {firstName}
        </h1>

        <p style={{ color: 'rgba(255, 255, 255, 0.84)', fontSize: '0.98rem' }}>
          Learn Anything. Teach Something. Grow Together. Keep steady momentum on your goals today.
        </p>
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
        <Link to="/dashboard/explore" className="btn btn-secondary">
          <Compass size={16} />
          Explore Skills
        </Link>
        <Link
          to="/dashboard/my-learning"
          className="btn"
          style={{
            backgroundColor: '#FFFFFF',
            color: 'var(--color-primary)',
          }}
        >
          Continue Learning
          <ArrowRight size={16} />
        </Link>
      </div>
    </motion.section>
  );
}
