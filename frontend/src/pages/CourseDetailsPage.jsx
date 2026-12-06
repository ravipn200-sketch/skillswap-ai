import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeft, ArrowRight, Bookmark, Clock, Globe, Star, Users } from 'lucide-react';
import {
  enrollInCourse,
  fetchCourseDetail,
  fetchCourseReviews,
  saveCourse,
  unsaveCourse,
} from '../services/courseService';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';
import CourseReviewSection from '../components/courses/CourseReviewSection';

export default function CourseDetailsPage() {
  const { courseId } = useParams();
  const navigate = useNavigate();

  const [course, setCourse] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [detailData, reviewsData] = await Promise.all([
        fetchCourseDetail(courseId),
        fetchCourseReviews(courseId),
      ]);
      setCourse(detailData);
      setReviews(reviewsData || []);
    } catch (err) {
      setError(err.message || 'Unable to load course details.');
    } finally {
      setLoading(false);
    }
  }, [courseId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleEnroll = async () => {
    if (!course) return;
    setBusy('enroll');
    try {
      await enrollInCourse(course.course_id);
      navigate(`/dashboard/learn/${course.course_id}`);
    } catch (err) {
      setError(err.message || 'Unable to enroll.');
    } finally {
      setBusy('');
    }
  };

  const handleToggleSave = async () => {
    if (!course) return;
    setBusy('save');
    try {
      if (course.is_saved) {
        await unsaveCourse(course.course_id);
        setCourse((prev) => ({ ...prev, is_saved: false }));
      } else {
        await saveCourse(course.course_id);
        setCourse((prev) => ({ ...prev, is_saved: true }));
      }
    } finally {
      setBusy('');
    }
  };

  if (loading) return <LoadingState message="Loading course details..." />;
  if (error) return <ErrorState title="Course unavailable" message={error} onRetry={loadData} />;
  if (!course) return null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <Link to="/dashboard/courses" className="btn btn-outline" style={{ padding: '0.45rem 0.9rem', fontSize: '0.86rem' }}>
          <ArrowLeft size={16} />
          Back to Marketplace
        </Link>
      </div>

      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="card"
        style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', padding: '2rem' }}
      >
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          <span className="badge badge-accent">{course.category}</span>
          <span className="badge badge-secondary">{course.difficulty}</span>
          <span className="badge badge-success">
            {course.is_free ? 'Free' : `${course.currency} ${course.price}`}
          </span>
        </div>

        <h1 style={{ fontSize: 'clamp(1.65rem, 3vw, 2.25rem)' }}>{course.title}</h1>
        <p style={{ fontSize: '1.02rem', color: 'var(--color-text-muted)' }}>
          {course.full_description}
        </p>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1.25rem', fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
          <span>
            <strong>Instructor:</strong> {course.instructor_name}
          </span>
          <span>
            <strong>Skill:</strong> {course.skill_name}
          </span>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
            <Globe size={15} />
            {course.language}
          </span>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
            <Clock size={15} />
            {course.estimated_duration} &bull; {course.lesson_count} lessons
          </span>
          {course.enrollment_count > 0 && (
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}>
              <Users size={15} />
              {course.enrollment_count} enrolled
            </span>
          )}
          {course.review_count > 0 && course.average_rating !== null && (
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem', color: 'var(--color-primary)', fontWeight: 700 }}>
              <Star size={15} fill="currentColor" />
              {course.average_rating} ({course.review_count})
            </span>
          )}
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
          {course.is_enrolled ? (
            <Link to={`/dashboard/learn/${course.course_id}`} className="btn btn-primary">
              Continue Learning
              <ArrowRight size={16} />
            </Link>
          ) : (
            <button
              type="button"
              className="btn btn-primary"
              disabled={busy === 'enroll'}
              onClick={handleEnroll}
            >
              {busy === 'enroll' ? 'Enrolling...' : 'Enroll Now'}
              <ArrowRight size={16} />
            </button>
          )}

          <button
            type="button"
            className="btn btn-outline"
            disabled={busy === 'save'}
            onClick={handleToggleSave}
          >
            <Bookmark size={16} fill={course.is_saved ? 'currentColor' : 'none'} />
            {course.is_saved ? 'Saved' : 'Save Course'}
          </button>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
            gap: '1rem',
            paddingTop: '0.5rem',
          }}
        >
          <div style={{ padding: '1rem', borderRadius: 'var(--radius-md)', backgroundColor: 'var(--color-bg-elevated)' }}>
            <h2 style={{ fontSize: '1.05rem', marginBottom: '0.5rem' }}>Learning Outcomes</h2>
            {course.learning_outcomes?.length > 0 ? (
              <ul style={{ margin: 0, paddingLeft: '1.1rem', fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
                {course.learning_outcomes.map((o) => <li key={o}>{o}</li>)}
              </ul>
            ) : (
              <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
                Practical mastery of {course.skill_name}.
              </p>
            )}
          </div>

          <div style={{ padding: '1rem', borderRadius: 'var(--radius-md)', backgroundColor: 'var(--color-bg-elevated)' }}>
            <h2 style={{ fontSize: '1.05rem', marginBottom: '0.5rem' }}>Prerequisites</h2>
            {course.prerequisites?.length > 0 ? (
              <ul style={{ margin: 0, paddingLeft: '1.1rem', fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
                {course.prerequisites.map((p) => <li key={p}>{p}</li>)}
              </ul>
            ) : (
              <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
                Open to all learners.
              </p>
            )}
          </div>
        </div>
      </motion.section>

      <CourseReviewSection
        courseId={course.course_id}
        reviews={reviews}
        isEnrolled={course.is_enrolled}
        onReviewAdded={(newRev) => setReviews((prev) => [newRev, ...prev])}
      />
    </div>
  );
}
