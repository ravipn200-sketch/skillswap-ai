import { useState } from 'react';
import { Flag, Heart, MessageSquare, Pin, Send, Trash2 } from 'lucide-react';
import { addPostComment, deleteCommunityPost, togglePostReaction, updateCommunityPost } from '../../services/communityService';

export default function CommunityPostCard({
  post,
  currentUserId,
  canModerate,
  onUpdated,
  onDeleted,
  onReport,
}) {
  const [commentText, setCommentText] = useState('');
  const [commenting, setCommenting] = useState(false);

  const isAuthor = post.author_id === currentUserId;

  const handleReact = async () => {
    const res = await togglePostReaction(post.post_id, 'like');
    onUpdated({
      ...post,
      reaction_count: res.reaction_count,
      liked_by_me: res.reacted,
    });
  };

  const handlePin = async () => {
    const updated = await updateCommunityPost(post.post_id, { pinned: !post.pinned });
    onUpdated(updated);
  };

  const handleDelete = async () => {
    await deleteCommunityPost(post.post_id);
    onDeleted(post.post_id);
  };

  const handleComment = async (e) => {
    e.preventDefault();
    if (!commentText.trim()) return;
    setCommenting(true);
    try {
      const comment = await addPostComment(post.post_id, { content: commentText.trim() });
      onUpdated({
        ...post,
        comment_count: (post.comment_count || 0) + 1,
        comments: [...(post.comments || []), comment],
      });
      setCommentText('');
    } finally {
      setCommenting(false);
    }
  };

  return (
    <article className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.75rem', flexWrap: 'wrap' }}>
        <div style={{ display: 'flex', gap: '0.45rem', flexWrap: 'wrap', alignItems: 'center' }}>
          <span className="badge badge-accent" style={{ textTransform: 'capitalize' }}>
            {post.post_type}
          </span>
          {post.pinned && (
            <span className="badge badge-secondary">
              <Pin size={12} /> Pinned
            </span>
          )}
          <span style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
            by <strong>{post.author_name}</strong> &bull; {new Date(post.created_at).toLocaleDateString()}
          </span>
        </div>

        <div style={{ display: 'flex', gap: '0.4rem' }}>
          {canModerate && (
            <button type="button" className="btn btn-outline" style={{ padding: '0.3rem 0.55rem', fontSize: '0.78rem' }} onClick={handlePin}>
              <Pin size={13} /> {post.pinned ? 'Unpin' : 'Pin'}
            </button>
          )}
          {(isAuthor || canModerate) && (
            <button type="button" className="btn btn-outline" style={{ padding: '0.3rem 0.55rem', fontSize: '0.78rem' }} onClick={handleDelete}>
              <Trash2 size={13} />
            </button>
          )}
          <button type="button" className="btn btn-outline" style={{ padding: '0.3rem 0.55rem', fontSize: '0.78rem' }} onClick={() => onReport('post', post.post_id)} title="Report post">
            <Flag size={13} />
          </button>
        </div>
      </div>

      <h3 style={{ fontSize: '1.15rem' }}>{post.title}</h3>
      <p style={{ fontSize: '0.94rem', color: 'var(--color-text)', whiteSpace: 'pre-wrap' }}>{post.content}</p>

      <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
        <button
          type="button"
          className={`btn ${post.liked_by_me ? 'btn-secondary' : 'btn-outline'}`}
          style={{ padding: '0.38rem 0.8rem', fontSize: '0.82rem' }}
          onClick={handleReact}
        >
          <Heart size={14} fill={post.liked_by_me ? 'currentColor' : 'none'} />
          {post.reaction_count}
        </button>
        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.84rem', color: 'var(--color-text-muted)' }}>
          <MessageSquare size={14} />
          {post.comment_count} comments
        </span>
      </div>

      {(post.comments || []).length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem', paddingLeft: '0.85rem', borderLeft: '2px solid var(--color-border)' }}>
          {post.comments.map((c) => (
            <div key={c.comment_id} style={{ fontSize: '0.86rem' }}>
              <strong style={{ color: 'var(--color-primary)' }}>{c.author_name}:</strong> {c.content}
            </div>
          ))}
        </div>
      )}

      <form onSubmit={handleComment} style={{ display: 'flex', gap: '0.5rem' }}>
        <input
          type="text"
          className="form-input"
          style={{ padding: '0.5rem 0.85rem', fontSize: '0.86rem' }}
          placeholder="Write a reply..."
          value={commentText}
          onChange={(e) => setCommentText(e.target.value)}
        />
        <button type="submit" className="btn btn-primary" disabled={commenting} style={{ padding: '0.5rem 0.85rem', fontSize: '0.84rem' }}>
          <Send size={14} />
        </button>
      </form>
    </article>
  );
}
