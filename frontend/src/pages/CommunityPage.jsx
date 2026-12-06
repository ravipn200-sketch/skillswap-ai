import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Lock, MessageSquare, Plus, Search, Users } from 'lucide-react';
import { fetchCommunities, joinCommunity } from '../services/communityService';
import { fetchSkillCategories } from '../services/skillService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';

export default function CommunityPage() {
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('');
  const [myOnly, setMyOnly] = useState(false);
  const [sort, setSort] = useState('popular');

  const [categories, setCategories] = useState([]);
  const [communities, setCommunities] = useState({ items: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [joiningId, setJoiningId] = useState('');

  useEffect(() => {
    fetchSkillCategories().then((c) => setCategories(c || [])).catch(() => {});
  }, []);

  const loadCommunities = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const params = { sort, my_only: myOnly };
      if (query.trim()) params.q = query.trim();
      if (category) params.category = category;
      const data = await fetchCommunities(params);
      setCommunities(data || { items: [], total: 0 });
    } catch (err) {
      setError(err.message || 'Unable to load communities.');
    } finally {
      setLoading(false);
    }
  }, [query, category, myOnly, sort]);

  useEffect(() => {
    const timer = setTimeout(loadCommunities, 180);
    return () => clearTimeout(timer);
  }, [loadCommunities]);

  const handleJoin = async (communityId) => {
    setJoiningId(communityId);
    try {
      const updated = await joinCommunity(communityId);
      setCommunities((prev) => ({
        ...prev,
        items: prev.items.map((c) => (c.community_id === communityId ? updated : c)),
      }));
    } finally {
      setJoiningId('');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="card"
        style={{ backgroundColor: 'var(--color-primary)', color: '#FFFFFF', padding: '2rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
          <span className="badge badge-accent">
            <Users size={13} />
            Learning Communities
          </span>
          <Link to="/dashboard/community/create" className="btn btn-secondary" style={{ padding: '0.45rem 0.95rem', fontSize: '0.84rem' }}>
            <Plus size={15} />
            Create Community
          </Link>
        </div>

        <h1 style={{ color: '#FFFFFF', fontSize: 'clamp(1.65rem, 3vw, 2.25rem)' }}>
          Learn &amp; Discuss Together
        </h1>
        <p style={{ color: 'rgba(255, 255, 255, 0.85)', maxWidth: '640px' }}>
          Join subject-focused study groups, ask questions, share resources, and showcase your
          projects across every skill category.
        </p>

        <div style={{ position: 'relative', maxWidth: '580px' }}>
          <Search size={17} style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--color-text-muted)' }} />
          <input
            type="search"
            className="form-input"
            style={{ paddingLeft: '2.6rem', borderRadius: 'var(--radius-pill)', backgroundColor: '#FFFFFF' }}
            placeholder="Search communities (e.g., Python, Photography, Kannada)..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
      </motion.section>

      <div className="card" style={{ padding: '1rem 1.25rem', display: 'flex', flexWrap: 'wrap', gap: '0.85rem', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
          <select className="form-input" style={{ width: 'auto' }} value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All Categories</option>
            {categories.map((c) => <option key={c.slug} value={c.name}>{c.name}</option>)}
          </select>

          <select className="form-input" style={{ width: 'auto' }} value={sort} onChange={(e) => setSort(e.target.value)}>
            <option value="popular">Popular</option>
            <option value="newest">Recently Created</option>
          </select>
        </div>

        <button
          type="button"
          className={`btn ${myOnly ? 'btn-primary' : 'btn-outline'}`}
          onClick={() => setMyOnly((prev) => !prev)}
        >
          My Communities
        </button>
      </div>

      {loading ? (
        <LoadingState message="Loading learning communities..." />
      ) : error ? (
        <ErrorState title="Could not load communities" message={error} onRetry={loadCommunities} />
      ) : communities.items.length === 0 ? (
        <EmptyState
          title="No communities found"
          description="Create the first community for this topic and invite fellow learners."
          action={
            <Link to="/dashboard/community/create" className="btn btn-primary">
              <Plus size={16} /> Create Community
            </Link>
          }
        />
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.25rem' }}>
          {communities.items.map((comm) => (
            <article key={comm.community_id} className="card card-interactive" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem' }}>
                <span className="badge badge-accent">{comm.category}</span>
                <span className="badge badge-secondary">
                  {comm.visibility !== 'public' && <Lock size={12} />} {comm.visibility}
                </span>
              </div>

              <h3 style={{ fontSize: '1.12rem' }}>{comm.name}</h3>
              <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)', flex: 1 }}>{comm.description}</p>

              <div style={{ display: 'flex', gap: '1rem', fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
                  <Users size={14} /> {comm.member_count} members
                </span>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
                  <MessageSquare size={14} /> {comm.post_count} posts
                </span>
              </div>

              <div style={{ display: 'flex', gap: '0.5rem', paddingTop: '0.25rem' }}>
                <Link to={`/dashboard/community/${comm.community_id}`} className="btn btn-outline" style={{ flex: 1, padding: '0.5rem 0.75rem', fontSize: '0.85rem' }}>
                  View Forum
                </Link>
                {!comm.is_member && (
                  <button
                    type="button"
                    className="btn btn-primary"
                    style={{ flex: 1, padding: '0.5rem 0.75rem', fontSize: '0.85rem' }}
                    disabled={joiningId === comm.community_id}
                    onClick={() => handleJoin(comm.community_id)}
                  >
                    {joiningId === comm.community_id ? 'Joining...' : 'Join'}
                  </button>
                )}
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
