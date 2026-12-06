import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen } from 'lucide-react';
import { fetchEnrollments } from '../services/courseService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import EnrollmentCard from '../components/courses/EnrollmentCard';

export default function MyLearningPage() {
  const [enrollments, setEnrollments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadEnrollments = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchEnrollments();
      setEnrollments(data || []);
    } catch (err) {
      setError(err.message || 'Unable to load your enrolled courses.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadEnrollments();
  }, [loadEnrollments]);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <span className="badge badge-accent">
            <BookOpen size={13} />
            My Learning
          </span>
          <h1 style={{ fontSize: '1.75rem', marginTop: '0.35rem' }}>Enrolled Courses</h1>
        </div>
        <Link to="/dashboard/courses" className="btn btn-primary">
          Browse Marketplace
          <ArrowRight size={15} />
        </Link>
      </div>

      {loading ? (
        <LoadingState message="Loading your enrollments..." />
      ) : error ? (
        <ErrorState title="Could not load enrollments" message={error} onRetry={loadEnrollments} />
      ) : enrollments.length === 0 ? (
        <EmptyState
          title="You have not enrolled in any courses yet"
          description="Explore the Course Marketplace to enroll in structured courses across any skill."
          action={
            <Link to="/dashboard/courses" className="btn btn-primary">
              Explore Courses
            </Link>
          }
        />
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
            gap: '1.25rem',
          }}
        >
          {enrollments.map((enrollment) => (
            <EnrollmentCard key={enrollment.enrollment_id} enrollment={enrollment} />
          ))}
        </div>
      )}
    </div>
  );
}
