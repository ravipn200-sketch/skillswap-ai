import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, LogOut, Plus, Users } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import {
  createCommunityPost,
  fetchCommunityDetail,
  fetchCommunityPosts,
  joinCommunity,
  leaveCommunity,
} from '../services/communityService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import CommunityPostCard from '../components/community/CommunityPostCard';
import ReportContentModal from '../components/common/ReportContentModal';

export default function CommunityDetailsPage() {
  const { communityId } = useParams();
  const { user } = useAuth();

  const [community, setCommunity] = useState(null);
  const [posts, setPosts] = useState([]);
  const [sort, setSort] = useState('recent');
  const [postTypeFilter, setPostTypeFilter] = useState('');

  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [postType, setPostType] = useState('general');
  const [posting, setPosting] = useState(false);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [reportTarget, setReportTarget] = useState(null);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [comm, postData] = await Promise.all([
        fetchCommunityDetail(communityId),
        fetchCommunityPosts(communityId, { sort, post_type: postTypeFilter || undefined }),
      ]);
      setCommunity(comm);
      setPosts(postData?.items || []);
    } catch (err) {
      setError(err.message || 'Unable to load community.');
    } finally {
      setLoading(false);
    }
  }, [communityId, sort, postTypeFilter]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleCreatePost = async (e) => {
    e.preventDefault();
    setPosting(true);
    try {
      const created = await createCommunityPost(communityId, {
        title,
        content,
        post_type: postType,
      });
      setPosts((prev) => [created, ...prev]);
      setTitle('');
      setContent('');
    } finally {
      setPosting(false);
    }
  };

  if (loading) return <LoadingState message="Loading community forum..." />;
  if (error) return <ErrorState title="Community unavailable" message={error} onRetry={loadAll} />;
  if (!community) return null;

  const canModerate = community.my_role === 'owner' || community.my_role === 'moderator';

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <Link to="/dashboard/community" className="btn btn-outline" style={{ padding: '0.45rem 0.9rem', fontSize: '0.86rem' }}>
          <ArrowLeft size={16} /> Back to Communities
        </Link>
      </div>

      <section className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', padding: '1.75rem' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            <span className="badge badge-accent">{community.category}</span>
            <span className="badge badge-secondary">
              <Users size={13} /> {community.member_count} members
            </span>
          </div>
          <h1 style={{ fontSize: '1.75rem' }}>{community.name}</h1>
          <p style={{ color: 'var(--color-text-muted)', maxWidth: '620px' }}>{community.description}</p>
        </div>

        {community.is_member ? (
          community.my_role !== 'owner' && (
            <button type="button" className="btn btn-outline" onClick={async () => { await leaveCommunity(communityId); loadAll(); }}>
              <LogOut size={15} /> Leave
            </button>
          )
        ) : (
          <button type="button" className="btn btn-primary" onClick={async () => { await joinCommunity(communityId); loadAll(); }}>
            Join Community
          </button>
        )}
      </section>

      {community.is_member && (
        <form onSubmit={handleCreatePost} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
          <h2 style={{ fontSize: '1.15rem' }}>Start a Discussion</h2>
          <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '0.75rem' }}>
            <input type="text" required minLength={3} className="form-input" placeholder="Post title *" value={title} onChange={(e) => setTitle(e.target.value)} />
            <select className="form-input" value={postType} onChange={(e) => setPostType(e.target.value)}>
              <option value="general">General</option>
              <option value="question">Question</option>
              <option value="resource">Resource</option>
              <option value="showcase">Showcase</option>
              <option value="announcement">Announcement</option>
            </select>
          </div>
          <textarea rows={3} required minLength={3} className="form-input" placeholder="Share thoughts, questions, or helpful resources..." value={content} onChange={(e) => setContent(e.target.value)} />
          <button type="submit" className="btn btn-primary" disabled={posting} style={{ width: 'fit-content' }}>
            <Plus size={15} /> {posting ? 'Posting...' : 'Publish Post'}
          </button>
        </form>
      )}

      <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
        <select className="form-input" style={{ width: 'auto' }} value={sort} onChange={(e) => setSort(e.target.value)}>
          <option value="recent">Recent</option>
          <option value="popular">Popular</option>
          <option value="unanswered">Unanswered</option>
        </select>
        <select className="form-input" style={{ width: 'auto' }} value={postTypeFilter} onChange={(e) => setPostTypeFilter(e.target.value)}>
          <option value="">All Post Types</option>
          <option value="general">General</option>
          <option value="question">Question</option>
          <option value="resource">Resource</option>
          <option value="showcase">Showcase</option>
        </select>
      </div>

      {posts.length === 0 ? (
        <EmptyState title="No discussions yet" description="Start the first conversation in this community." />
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {posts.map((post) => (
            <CommunityPostCard
              key={post.post_id}
              post={post}
              currentUserId={user?.id}
              canModerate={canModerate}
              onUpdated={(updated) =>
                setPosts((prev) => prev.map((p) => (p.post_id === updated.post_id ? updated : p)))
              }
              onDeleted={(pid) => setPosts((prev) => prev.filter((p) => p.post_id !== pid))}
              onReport={(type, id) => setReportTarget({ type, id })}
            />
          ))}
        </div>
      )}

      {reportTarget && (
        <ReportContentModal
          targetType={reportTarget.type}
          targetId={reportTarget.id}
          onClose={() => setReportTarget(null)}
        />
      )}
    </div>
  );
}
