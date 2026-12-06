import { ArrowDown, ArrowUp, Plus, Trash2 } from 'lucide-react';
import LessonEditor from './LessonEditor';

function createEmptyLesson() {
  return {
    lesson_id: crypto.randomUUID ? crypto.randomUUID() : `lesson-${Date.now()}-${Math.random()}`,
    title: '',
    content_type: 'text',
    video_url: '',
    text_content: '',
    duration_minutes: 15,
    resources: [],
  };
}

export default function CurriculumBuilder({ sections = [], onChange }) {
  const addSection = () => {
    onChange([
      ...sections,
      {
        section_id: crypto.randomUUID ? crypto.randomUUID() : `sec-${Date.now()}`,
        title: `Module ${sections.length + 1}`,
        lessons: [createEmptyLesson()],
      },
    ]);
  };

  const moveSection = (idx, dir) => {
    const target = idx + dir;
    if (target < 0 || target >= sections.length) return;
    const next = [...sections];
    [next[idx], next[target]] = [next[target], next[idx]];
    onChange(next);
  };

  const updateSection = (idx, patch) => {
    const next = [...sections];
    next[idx] = { ...next[idx], ...patch };
    onChange(next);
  };

  const removeSection = (idx) => {
    onChange(sections.filter((_, i) => i !== idx));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <h2 style={{ fontSize: '1.35rem' }}>Curriculum &amp; Lesson Content</h2>
          <p style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
            Organize your course into modules and add video, text, or document lessons.
          </p>
        </div>
        <button type="button" className="btn btn-secondary" onClick={addSection}>
          <Plus size={16} />
          Add Section
        </button>
      </div>

      {sections.map((section, sIdx) => (
        <div
          key={section.section_id || sIdx}
          style={{
            padding: '1.1rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px solid var(--color-border)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.85rem',
          }}
        >
          <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', flexWrap: 'wrap' }}>
            <input
              type="text"
              className="form-input"
              style={{ flex: 1, minWidth: '200px', fontWeight: 700 }}
              placeholder="Section title"
              value={section.title}
              onChange={(e) => updateSection(sIdx, { title: e.target.value })}
            />
            <button
              type="button"
              className="btn btn-outline"
              style={{ padding: '0.45rem' }}
              disabled={sIdx === 0}
              onClick={() => moveSection(sIdx, -1)}
              aria-label="Move section up"
            >
              <ArrowUp size={15} />
            </button>
            <button
              type="button"
              className="btn btn-outline"
              style={{ padding: '0.45rem' }}
              disabled={sIdx === sections.length - 1}
              onClick={() => moveSection(sIdx, 1)}
              aria-label="Move section down"
            >
              <ArrowDown size={15} />
            </button>
            <button
              type="button"
              className="btn btn-outline"
              style={{ padding: '0.45rem' }}
              onClick={() => removeSection(sIdx)}
              aria-label="Delete section"
            >
              <Trash2 size={15} />
            </button>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.7rem' }}>
            {(section.lessons || []).map((lesson, lIdx) => (
              <LessonEditor
                key={lesson.lesson_id || lIdx}
                lesson={lesson}
                onChange={(updatedLesson) => {
                  const nextLessons = [...section.lessons];
                  nextLessons[lIdx] = updatedLesson;
                  updateSection(sIdx, { lessons: nextLessons });
                }}
                onRemove={() => {
                  updateSection(sIdx, {
                    lessons: section.lessons.filter((_, i) => i !== lIdx),
                  });
                }}
              />
            ))}
          </div>

          <button
            type="button"
            className="btn btn-outline"
            style={{ width: 'fit-content', padding: '0.45rem 0.85rem', fontSize: '0.84rem' }}
            onClick={() =>
              updateSection(sIdx, {
                lessons: [...(section.lessons || []), createEmptyLesson()],
              })
            }
          >
            <Plus size={15} />
            Add Lesson
          </button>
        </div>
      ))}
    </div>
  );
}
