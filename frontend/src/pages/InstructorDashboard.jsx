import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Archive, BookOpen, CheckCircle2, Eye, FileText, Plus, Users } from 'lucide-react';
import { fetchInstructorOverview, submitOrPublishCourse, updateCourse } from '../services/courseService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import StatCard from '../components/dashboard/StatCard';
import InstructorAssessmentsPanel from '../components/courses/InstructorAssessmentsPanel';

export default function InstructorDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedCourse, setSelectedCourse] = useState(null);

  const loadOverview = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetchInstructorOverview();
      setData(res);
    } catch (err) {
      setError(err.message || 'Unable to load instructor dashboard.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadOverview();
  }, [loadOverview]);

  const handlePublish = async (courseId) => {
    await submitOrPublishCourse(courseId, 'publish');
    loadOverview();
  };

  const handleArchive = async (courseId) => {
    await updateCourse(courseId, { status: 'archived' });
    loadOverview();
  };

  if (loading) return <LoadingState message="Loading instructor studio..." />;
  if (error) return <ErrorState title="Could not load studio" message={error} onRetry={loadOverview} />;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <span className="badge badge-accent">Instructor Studio</span>
          <h1 style={{ fontSize: '1.85rem', marginTop: '0.35rem' }}>Manage Your Courses</h1>
        </div>
        <Link to="/dashboard/instructor/courses/create" className="btn btn-primary">
          <Plus size={16} />
          Create Course
        </Link>
      </div>

      <section style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(195px, 1fr))', gap: '1rem' }}>
        <StatCard icon={BookOpen} label="Total Courses" value={data?.total_courses ?? 0} tone="accent" />
        <StatCard icon={CheckCircle2} label="Published" value={data?.published_courses ?? 0} tone="primary" />
        <StatCard icon={FileText} label="Drafts" value={data?.draft_courses ?? 0} tone="coral" />
        <StatCard
          icon={Users}
          label="Total Enrollments"
          value={data?.total_enrollments ?? 0}
          helper={`Avg completion: ${data?.average_completion_rate ?? 0}%`}
          tone="accent"
        />
      </section>

      {!data?.courses?.length ? (
        <EmptyState
          title="No courses created yet"
          description="Share your expertise by building your first structured course."
          action={
            <Link to="/dashboard/instructor/courses/create" className="btn btn-primary">
              <Plus size={16} />
              Create First Course
            </Link>
          }
        />
      ) : (
        <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', overflowX: 'auto' }}>
          <h2 style={{ fontSize: '1.25rem' }}>Your Courses</h2>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--color-border)' }}>
                <th style={{ padding: '0.65rem' }}>Title</th>
                <th style={{ padding: '0.65rem' }}>Category</th>
                <th style={{ padding: '0.65rem' }}>Status</th>
                <th style={{ padding: '0.65rem' }}>Enrollments</th>
                <th style={{ padding: '0.65rem' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {data.courses.map((c) => (
                <tr key={c.course_id} style={{ borderBottom: '1px solid var(--color-border)' }}>
                  <td style={{ padding: '0.75rem 0.65rem', fontWeight: 600, color: 'var(--color-primary)' }}>{c.title}</td>
                  <td style={{ padding: '0.75rem 0.65rem' }}>{c.category}</td>
                  <td style={{ padding: '0.75rem 0.65rem' }}>
                    <span className={`badge ${c.status === 'published' ? 'badge-success' : 'badge-secondary'}`}>
                      {c.status}
                    </span>
                  </td>
                  <td style={{ padding: '0.75rem 0.65rem' }}>{c.enrollment_count}</td>
                  <td style={{ padding: '0.75rem 0.65rem', display: 'flex', gap: '0.45rem', flexWrap: 'wrap' }}>
                    <Link
                      to={`/dashboard/courses/${c.course_id}`}
                      className="btn btn-outline"
                      style={{ padding: '0.35rem 0.65rem', fontSize: '0.8rem' }}
                    >
                      <Eye size={14} />
                      Preview
                    </Link>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      style={{ padding: '0.35rem 0.65rem', fontSize: '0.8rem' }}
                      onClick={() => setSelectedCourse(c)}
                    >
                      Quizzes &amp; Tasks
                    </button>
                    {c.status !== 'published' && (
                      <button
                        type="button"
                        className="btn btn-primary"
                        style={{ padding: '0.35rem 0.7rem', fontSize: '0.8rem' }}
                        onClick={() => handlePublish(c.course_id)}
                      >
                        Publish
                      </button>
                    )}
                    {c.status !== 'archived' && (
                      <button
                        type="button"
                        className="btn btn-outline"
                        style={{ padding: '0.35rem 0.65rem', fontSize: '0.8rem' }}
                        onClick={() => handleArchive(c.course_id)}
                      >
                        <Archive size={14} />
                        Archive
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {selectedCourse && (
        <InstructorAssessmentsPanel
          course={selectedCourse}
          onClose={() => setSelectedCourse(null)}
        />
      )}
    </div>
  );
}
