import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Bookmark, BookOpen, Clock, Star, Users } from 'lucide-react';

export default function CourseCard({
  course,
  onToggleSave,
  onEnroll,
  savingId,
  enrollingId,
}) {
  return (
    <motion.article
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="card card-interactive"
      style={{
        padding: 0,
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      <div
        style={{
          height: '138px',
          backgroundColor: 'var(--color-primary)',
          position: 'relative',
          display: 'grid',
          placeItems: 'center',
          color: 'var(--color-accent)',
        }}
      >
        {course.thumbnail_url ? (
          <img
            src={course.thumbnail_url}
            alt={course.title}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        ) : (
          <BookOpen size={34} />
        )}

        <span
          className="badge"
          style={{
            position: 'absolute',
            top: '0.75rem',
            right: '0.75rem',
            backgroundColor: course.is_free ? 'var(--color-accent)' : 'var(--color-secondary)',
            color: 'var(--color-primary)',
          }}
        >
          {course.is_free ? 'Free' : `${course.currency} ${course.price}`}
        </span>
      </div>

      <div style={{ padding: '1.2rem', display: 'flex', flexDirection: 'column', gap: '0.7rem', flex: 1 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
          <span className="badge badge-accent">{course.category}</span>
          <span className="badge badge-secondary">{course.difficulty}</span>
        </div>

        <h3 style={{ fontSize: '1.1rem' }}>{course.title}</h3>

        <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)', flex: 1 }}>
          {course.short_description}
        </p>

        <div style={{ fontSize: '0.82rem', color: 'var(--color-text-muted)' }}>
          <strong>Instructor:</strong> {course.instructor_name} &bull;{' '}
          <strong>Skill:</strong> {course.skill_name}
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.85rem', fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
            <Clock size={13} />
            {course.estimated_duration}
          </span>
          <span>{course.lesson_count} lessons</span>
          {course.enrollment_count > 0 && (
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
              <Users size={13} />
              {course.enrollment_count}
            </span>
          )}
          {course.review_count > 0 && course.average_rating !== null && (
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem', color: 'var(--color-primary)', fontWeight: 600 }}>
              <Star size={13} fill="currentColor" />
              {course.average_rating} ({course.review_count})
            </span>
          )}
        </div>

        <div style={{ display: 'flex', gap: '0.5rem', paddingTop: '0.35rem', flexWrap: 'wrap' }}>
          <Link
            to={`/dashboard/courses/${course.course_id}`}
            className="btn btn-outline"
            style={{ flex: 1, padding: '0.5rem 0.75rem', fontSize: '0.84rem' }}
          >
            View Course
          </Link>

          {course.is_enrolled ? (
            <Link
              to={`/dashboard/learn/${course.course_id}`}
              className="btn btn-primary"
              style={{ flex: 1, padding: '0.5rem 0.75rem', fontSize: '0.84rem' }}
            >
              Continue
              <ArrowRight size={14} />
            </Link>
          ) : (
            onEnroll && (
              <button
                type="button"
                className="btn btn-primary"
                style={{ flex: 1, padding: '0.5rem 0.75rem', fontSize: '0.84rem' }}
                disabled={enrollingId === course.course_id}
                onClick={() => onEnroll(course)}
              >
                {enrollingId === course.course_id ? 'Enrolling...' : 'Enroll'}
              </button>
            )
          )}

          {onToggleSave && (
            <button
              type="button"
              className={`btn ${course.is_saved ? 'btn-secondary' : 'btn-outline'}`}
              style={{ padding: '0.5rem 0.65rem' }}
              disabled={savingId === course.course_id}
              onClick={() => onToggleSave(course)}
              aria-label={course.is_saved ? 'Unsave course' : 'Save course'}
            >
              <Bookmark size={15} fill={course.is_saved ? 'currentColor' : 'none'} />
            </button>
          )}
        </div>
      </div>
    </motion.article>
  );
}
