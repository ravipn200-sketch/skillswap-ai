import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen } from 'lucide-react';
import CourseProgress from './CourseProgress';

export default function EnrollmentCard({ enrollment }) {
  return (
    <article className="card card-interactive" style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
        <div
          style={{
            width: '52px',
            height: '52px',
            borderRadius: '12px',
            backgroundColor: 'var(--color-primary)',
            color: 'var(--color-accent)',
            display: 'grid',
            placeItems: 'center',
            overflow: 'hidden',
            flexShrink: 0,
          }}
        >
          {enrollment.thumbnail_url ? (
            <img
              src={enrollment.thumbnail_url}
              alt={enrollment.course_title}
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            />
          ) : (
            <BookOpen size={22} />
          )}
        </div>
        <div style={{ minWidth: 0, flex: 1 }}>
          <h3 style={{ fontSize: '1.05rem' }}>{enrollment.course_title}</h3>
          <p style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)' }}>
            Instructor: {enrollment.instructor_name}
          </p>
        </div>
        <span className={`badge ${enrollment.status === 'completed' ? 'badge-success' : 'badge-accent'}`}>
          {enrollment.status}
        </span>
      </div>

      <CourseProgress
        completedCount={enrollment.completed_lessons?.length || 0}
        totalCount={enrollment.total_lessons || 0}
        percentage={enrollment.progress_percentage || 0}
      />

      <Link to={`/dashboard/learn/${enrollment.course_id}`} className="btn btn-primary" style={{ width: 'fit-content' }}>
        Continue Learning
        <ArrowRight size={15} />
      </Link>
    </article>
  );
}
