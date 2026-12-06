import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen, Clock } from 'lucide-react';

export default function ContinueLearning({ courses = [] }) {
  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem' }}>
        <div>
          <h2 style={{ fontSize: '1.25rem' }}>Continue Learning</h2>
          <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
            Pick up right where you left off in your enrolled courses.
          </p>
        </div>
        <Link to="/dashboard/my-learning" className="btn btn-outline" style={{ padding: '0.45rem 0.9rem', fontSize: '0.84rem' }}>
          View all
        </Link>
      </div>

      {courses.length === 0 ? (
        <div
          style={{
            padding: '2rem 1.25rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px dashed var(--color-border-strong)',
            textAlign: 'center',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '0.65rem',
          }}
        >
          <div
            style={{
              width: '44px',
              height: '44px',
              borderRadius: '50%',
              backgroundColor: 'var(--color-accent)',
              color: 'var(--color-primary)',
              display: 'grid',
              placeItems: 'center',
            }}
          >
            <BookOpen size={20} />
          </div>
          <strong style={{ color: 'var(--color-primary)' }}>No enrolled courses yet</strong>
          <p style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)', maxWidth: '380px' }}>
            Once you enroll in a course, your active lessons and progress will appear here.
          </p>
          <Link to="/dashboard/courses" className="btn btn-primary" style={{ marginTop: '0.25rem' }}>
            Browse Courses
            <ArrowRight size={15} />
          </Link>
        </div>
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
            gap: '1rem',
          }}
        >
          {courses.map((course) => (
            <article
              key={course.id}
              style={{
                borderRadius: 'var(--radius-md)',
                border: '1px solid var(--color-border)',
                backgroundColor: 'var(--color-bg-elevated)',
                overflow: 'hidden',
                display: 'flex',
                flexDirection: 'column',
              }}
            >
              <div
                style={{
                  height: '110px',
                  backgroundColor: 'var(--color-primary)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'var(--color-accent)',
                }}
              >
                {course.thumbnail ? (
                  <img
                    src={course.thumbnail}
                    alt={course.title}
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                  />
                ) : (
                  <BookOpen size={30} />
                )}
              </div>

              <div style={{ padding: '1rem', display: 'flex', flexDirection: 'column', gap: '0.65rem', flex: 1 }}>
                <h3 style={{ fontSize: '1.02rem' }}>{course.title}</h3>
                <p style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)' }}>
                  Instructor: {course.instructor}
                </p>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem', marginBottom: '0.25rem' }}>
                    <span>Progress</span>
                    <strong>{course.progress_percent}%</strong>
                  </div>
                  <div
                    style={{
                      height: '7px',
                      borderRadius: 'var(--radius-pill)',
                      backgroundColor: 'var(--color-border)',
                      overflow: 'hidden',
                    }}
                  >
                    <div
                      style={{
                        height: '100%',
                        width: `${course.progress_percent}%`,
                        backgroundColor: 'var(--color-primary)',
                      }}
                    />
                  </div>
                </div>

                {course.last_accessed && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.78rem', color: 'var(--color-text-muted)' }}>
                    <Clock size={13} />
                    <span>Last accessed {new Date(course.last_accessed).toLocaleDateString()}</span>
                  </div>
                )}

                <Link
                  to="/dashboard/my-learning"
                  className="btn btn-primary"
                  style={{ marginTop: 'auto', padding: '0.55rem 0.9rem', fontSize: '0.85rem' }}
                >
                  Continue Learning
                  <ArrowRight size={14} />
                </Link>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
