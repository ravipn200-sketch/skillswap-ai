import { ArrowLeft, ArrowRight, CheckCircle2, ExternalLink, FileText, Video } from 'lucide-react';

export default function CoursePlayer({
  lesson,
  isCompleted,
  hasPrev,
  hasNext,
  marking,
  onPrev,
  onNext,
  onMarkComplete,
}) {
  if (!lesson) {
    return (
      <div className="card" style={{ padding: '2rem', textAlign: 'center' }}>
        <p style={{ color: 'var(--color-text-muted)' }}>Select a lesson from the curriculum to begin.</p>
      </div>
    );
  }

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', padding: '1.75rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <span className="badge badge-accent">{lesson.duration_minutes} min</span>
          <h2 style={{ fontSize: '1.5rem', marginTop: '0.4rem' }}>{lesson.title}</h2>
        </div>

        <button
          type="button"
          className={`btn ${isCompleted ? 'btn-secondary' : 'btn-primary'}`}
          disabled={isCompleted || marking}
          onClick={onMarkComplete}
        >
          <CheckCircle2 size={16} />
          {isCompleted ? 'Completed' : marking ? 'Saving...' : 'Mark as Complete'}
        </button>
      </div>

      {lesson.video_url && (
        <div
          style={{
            padding: '1.25rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-primary)',
            color: '#FFFFFF',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '1rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <Video size={22} />
            <div>
              <strong>Video Lesson Resource</strong>
              <div style={{ fontSize: '0.82rem', opacity: 0.85 }}>{lesson.video_url}</div>
            </div>
          </div>
          <a
            href={lesson.video_url}
            target="_blank"
            rel="noreferrer"
            className="btn btn-secondary"
            style={{ padding: '0.45rem 0.9rem', fontSize: '0.84rem' }}
          >
            Open Video
            <ExternalLink size={14} />
          </a>
        </div>
      )}

      {lesson.text_content && (
        <div
          style={{
            padding: '1.25rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px solid var(--color-border)',
            whiteSpace: 'pre-wrap',
            lineHeight: 1.7,
          }}
        >
          {lesson.text_content}
        </div>
      )}

      {(lesson.resources || []).length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem' }}>
          <strong style={{ fontSize: '0.95rem', color: 'var(--color-primary)' }}>
            Lesson Resources
          </strong>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.55rem' }}>
            {lesson.resources.map((res, idx) => (
              <a
                key={`${res.title}-${idx}`}
                href={res.url}
                target="_blank"
                rel="noreferrer"
                className="btn btn-outline"
                style={{ padding: '0.45rem 0.85rem', fontSize: '0.84rem' }}
              >
                <FileText size={14} />
                {res.title}
                <ExternalLink size={13} />
              </a>
            ))}
          </div>
        </div>
      )}

      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          paddingTop: '1rem',
          borderTop: '1px solid var(--color-border)',
        }}
      >
        <button type="button" className="btn btn-outline" disabled={!hasPrev} onClick={onPrev}>
          <ArrowLeft size={16} />
          Previous Lesson
        </button>
        <button type="button" className="btn btn-primary" disabled={!hasNext} onClick={onNext}>
          Next Lesson
          <ArrowRight size={16} />
        </button>
      </div>
    </div>
  );
}
