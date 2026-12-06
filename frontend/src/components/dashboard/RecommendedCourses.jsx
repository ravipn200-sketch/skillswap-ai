import { Clock, Eye, Sparkles } from 'lucide-react';

export default function RecommendedCourses({ courses = [], isDemo = true, onViewCourse }) {
  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <h2 style={{ fontSize: '1.25rem' }}>Recommended Courses</h2>
          <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
            Curated learning paths aligned with your onboarding interests.
          </p>
        </div>
        {isDemo && (
          <span className="badge badge-secondary">
            <Sparkles size={13} />
            Sample / Demo Preview
          </span>
        )}
      </div>

      {courses.length === 0 ? (
        <p style={{ color: 'var(--color-text-muted)', fontSize: '0.92rem' }}>
          No matching courses found for your current search.
        </p>
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
            gap: '1rem',
          }}
        >
          {courses.map((course) => (
            <article
              key={course.id}
              className="card-interactive"
              style={{
                borderRadius: 'var(--radius-md)',
                border: '1px solid var(--color-border)',
                backgroundColor: 'var(--color-bg-elevated)',
                padding: '1.15rem',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.7rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.5rem', flexWrap: 'wrap' }}>
                <span className="badge badge-accent">{course.category}</span>
                <span className="badge badge-secondary">{course.difficulty}</span>
              </div>

              <h3 style={{ fontSize: '1.03rem' }}>{course.title}</h3>

              <p style={{ fontSize: '0.87rem', color: 'var(--color-text-muted)', flex: 1 }}>
                {course.description}
              </p>

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
                <span>{course.instructor}</span>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
                  <Clock size={13} />
                  {course.duration}
                </span>
              </div>

              <button
                type="button"
                className="btn btn-outline"
                style={{ padding: '0.52rem 0.9rem', fontSize: '0.85rem', width: '100%' }}
                onClick={() => onViewCourse(course)}
              >
                <Eye size={15} />
                View Course
              </button>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
