import { useState } from 'react';
import { Plus, Trash2 } from 'lucide-react';

export default function LessonEditor({ lesson, onChange, onRemove }) {
  const [resTitle, setResTitle] = useState('');
  const [resUrl, setResUrl] = useState('');
  const [resType, setResType] = useState('link');

  const addResource = () => {
    if (!resTitle.trim() || !resUrl.trim()) return;
    onChange({
      ...lesson,
      resources: [
        ...(lesson.resources || []),
        { title: resTitle.trim(), resource_type: resType, url: resUrl.trim() },
      ],
    });
    setResTitle('');
    setResUrl('');
  };

  return (
    <div
      style={{
        padding: '0.9rem',
        borderRadius: 'var(--radius-sm)',
        backgroundColor: 'var(--color-surface)',
        border: '1px solid var(--color-border)',
        display: 'flex',
        flexDirection: 'column',
        gap: '0.7rem',
      }}
    >
      <div style={{ display: 'flex', gap: '0.6rem', alignItems: 'center', flexWrap: 'wrap' }}>
        <input
          type="text"
          className="form-input"
          style={{ flex: 1, minWidth: '180px' }}
          placeholder="Lesson title *"
          value={lesson.title}
          onChange={(e) => onChange({ ...lesson, title: e.target.value })}
        />
        <select
          className="form-input"
          style={{ width: 'auto' }}
          value={lesson.content_type}
          onChange={(e) => onChange({ ...lesson, content_type: e.target.value })}
        >
          <option value="text">Text Lesson</option>
          <option value="video">Video Lesson</option>
          <option value="mixed">Video + Text</option>
        </select>
        <input
          type="number"
          min={1}
          max={600}
          className="form-input"
          style={{ width: '90px' }}
          value={lesson.duration_minutes}
          onChange={(e) =>
            onChange({ ...lesson, duration_minutes: Math.max(1, Number(e.target.value) || 10) })
          }
          title="Duration in minutes"
        />
        <button
          type="button"
          className="btn btn-outline"
          style={{ padding: '0.45rem 0.65rem' }}
          onClick={onRemove}
          aria-label="Delete lesson"
        >
          <Trash2 size={14} />
        </button>
      </div>

      {(lesson.content_type === 'video' || lesson.content_type === 'mixed') && (
        <input
          type="url"
          className="form-input"
          placeholder="Video URL (e.g., https://youtube.com/... or MP4 link)"
          value={lesson.video_url || ''}
          onChange={(e) => onChange({ ...lesson, video_url: e.target.value })}
        />
      )}

      <textarea
        rows={3}
        className="form-input"
        placeholder="Lesson notes, explanation, or reading content..."
        value={lesson.text_content || ''}
        onChange={(e) => onChange({ ...lesson, text_content: e.target.value })}
      />

      {/* Resources */}
      <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', alignItems: 'center' }}>
        <input
          type="text"
          className="form-input"
          style={{ flex: 1, minWidth: '140px', padding: '0.45rem 0.7rem', fontSize: '0.84rem' }}
          placeholder="Resource title (PDF / Link)"
          value={resTitle}
          onChange={(e) => setResTitle(e.target.value)}
        />
        <select
          className="form-input"
          style={{ width: 'auto', padding: '0.45rem 0.7rem', fontSize: '0.84rem' }}
          value={resType}
          onChange={(e) => setResType(e.target.value)}
        >
          <option value="link">Link</option>
          <option value="pdf">PDF</option>
          <option value="document">Document</option>
        </select>
        <input
          type="url"
          className="form-input"
          style={{ flex: 1, minWidth: '160px', padding: '0.45rem 0.7rem', fontSize: '0.84rem' }}
          placeholder="https://..."
          value={resUrl}
          onChange={(e) => setResUrl(e.target.value)}
        />
        <button
          type="button"
          className="btn btn-outline"
          style={{ padding: '0.45rem 0.75rem', fontSize: '0.82rem' }}
          onClick={addResource}
        >
          <Plus size={14} />
          Add Resource
        </button>
      </div>

      {(lesson.resources || []).length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
          {lesson.resources.map((res, rIdx) => (
            <span key={`${res.title}-${rIdx}`} className="badge badge-accent">
              {res.resource_type.toUpperCase()}: {res.title}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
