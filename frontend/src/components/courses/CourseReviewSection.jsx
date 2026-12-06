import { useState } from 'react';
import { Star } from 'lucide-react';
import { createCourseReview } from '../../services/courseService';

export default function CourseReviewSection({
  courseId,
  reviews = [],
  isEnrolled = false,
  onReviewAdded,
}) {
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const created = await createCourseReview(courseId, { rating, comment });
      onReviewAdded(created);
      setComment('');
    } catch (err) {
      setError(err.message || 'Unable to submit review.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
      <h2 style={{ fontSize: '1.3rem' }}>Student Reviews ({reviews.length})</h2>

      {isEnrolled && (
        <form
          onSubmit={handleSubmit}
          style={{
            padding: '1rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px solid var(--color-border)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.85rem',
          }}
        >
          <strong style={{ fontSize: '0.95rem', color: 'var(--color-primary)' }}>
            Leave a review
          </strong>

          {error && (
            <div style={{ padding: '0.65rem 0.85rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.85rem' }}>
              {error}
            </div>
          )}

          <div style={{ display: 'flex', gap: '0.4rem', alignItems: 'center' }}>
            {[1, 2, 3, 4, 5].map((star) => (
              <button
                key={star}
                type="button"
                onClick={() => setRating(star)}
                style={{
                  background: 'none',
                  border: 'none',
                  cursor: 'pointer',
                  color: star <= rating ? '#D97706' : 'var(--color-border-strong)',
                  padding: '0.15rem',
                }}
                aria-label={`Rate ${star} stars`}
              >
                <Star size={20} fill={star <= rating ? 'currentColor' : 'none'} />
              </button>
            ))}
          </div>

          <textarea
            rows={2}
            required
            minLength={5}
            className="form-input"
            placeholder="Share what helped you most in this course..."
            value={comment}
            onChange={(e) => setComment(e.target.value)}
          />

          <button type="submit" className="btn btn-primary" disabled={submitting} style={{ width: 'fit-content' }}>
            {submitting ? 'Submitting...' : 'Submit Review'}
          </button>
        </form>
      )}

      {reviews.length === 0 ? (
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.92rem' }}>
          No reviews yet. Be the first enrolled learner to share feedback!
        </p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
          {reviews.map((rev) => (
            <div
              key={rev.review_id}
              style={{
                padding: '0.95rem 1.1rem',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-bg-elevated)',
                border: '1px solid var(--color-border)',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.35rem',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem' }}>
                <strong style={{ color: 'var(--color-primary)' }}>{rev.reviewer_name}</strong>
                <span className="badge badge-accent">{rev.rating} / 5 ★</span>
              </div>
              <p style={{ fontSize: '0.9rem', color: 'var(--color-text)' }}>{rev.comment}</p>
              <span style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
                {new Date(rev.created_at).toLocaleDateString()}
              </span>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
