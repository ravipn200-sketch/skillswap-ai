import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, PlayCircle } from 'lucide-react';
import {
  fetchAssignments,
  fetchCourseCurriculum,
  fetchCourseQuizzes,
  fetchEnrollments,
  markLessonComplete,
} from '../services/courseService';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';
import CourseProgress from '../components/courses/CourseProgress';
import CoursePlayer from '../components/courses/CoursePlayer';
import QuizPlayer from '../components/courses/QuizPlayer';
import AssignmentPanel from '../components/courses/AssignmentPanel';

export default function CourseLearningPage() {
  const { courseId } = useParams();

  const [curriculum, setCurriculum] = useState(null);
  const [enrollment, setEnrollment] = useState(null);
  const [quizzes, setQuizzes] = useState([]);
  const [assignments, setAssignments] = useState([]);
  const [activeLessonId, setActiveLessonId] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [marking, setMarking] = useState(false);

  const loadLearningSpace = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [currData, enrollList, quizData, assignData] = await Promise.all([
        fetchCourseCurriculum(courseId),
        fetchEnrollments(),
        fetchCourseQuizzes(courseId),
        fetchAssignments(courseId),
      ]);
      setCurriculum(currData);
      const match = (enrollList || []).find((e) => e.course_id === courseId) || null;
      setEnrollment(match);
      setQuizzes(quizData || []);
      setAssignments(assignData || []);

      const firstLesson = currData?.sections?.[0]?.lessons?.[0];
      if (firstLesson) {
        setActiveLessonId((prev) => prev || firstLesson.lesson_id);
      }
    } catch (err) {
      setError(err.message || 'Unable to load course player.');
    } finally {
      setLoading(false);
    }
  }, [courseId]);

  useEffect(() => {
    loadLearningSpace();
  }, [loadLearningSpace]);

  const flatLessons = useMemo(() => {
    return (curriculum?.sections || []).flatMap((sec) => sec.lessons || []);
  }, [curriculum]);

  const activeIndex = flatLessons.findIndex((l) => l.lesson_id === activeLessonId);
  const activeLesson = activeIndex >= 0 ? flatLessons[activeIndex] : flatLessons[0];
  const completedSet = new Set(enrollment?.completed_lessons || []);

  const handleMarkComplete = async () => {
    if (!activeLesson) return;
    setMarking(true);
    try {
      const updated = await markLessonComplete(activeLesson.lesson_id, courseId);
      setEnrollment(updated);
    } finally {
      setMarking(false);
    }
  };

  if (loading) return <LoadingState message="Loading course learning space..." />;
  if (error) return <ErrorState title="Access unavailable" message={error} onRetry={loadLearningSpace} />;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <Link to="/dashboard/my-learning" className="btn btn-outline" style={{ padding: '0.45rem 0.9rem', fontSize: '0.86rem' }}>
          <ArrowLeft size={16} />
          My Learning
        </Link>

        <div style={{ flex: 1, minWidth: '240px', maxWidth: '420px' }}>
          <CourseProgress
            completedCount={completedSet.size}
            totalCount={flatLessons.length}
            percentage={enrollment?.progress_percentage || 0}
          />
        </div>
      </div>

      <h1 style={{ fontSize: '1.75rem' }}>{curriculum?.title}</h1>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
          gap: '1.5rem',
          alignItems: 'start',
        }}
      >
        {/* Curriculum Sidebar */}
        <aside className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxWidth: '380px', width: '100%' }}>
          <h2 style={{ fontSize: '1.15rem' }}>Course Curriculum</h2>
          {(curriculum?.sections || []).map((sec) => (
            <div key={sec.section_id} style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
              <strong style={{ fontSize: '0.9rem', color: 'var(--color-primary)' }}>{sec.title}</strong>
              {(sec.lessons || []).map((lesson) => {
                const isActive = activeLesson?.lesson_id === lesson.lesson_id;
                const done = completedSet.has(lesson.lesson_id);
                return (
                  <button
                    key={lesson.lesson_id}
                    type="button"
                    onClick={() => setActiveLessonId(lesson.lesson_id)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: '0.5rem',
                      padding: '0.6rem 0.75rem',
                      borderRadius: 'var(--radius-sm)',
                      border: isActive ? '1.5px solid var(--color-primary)' : '1px solid var(--color-border)',
                      backgroundColor: isActive ? 'var(--color-accent)' : 'var(--color-bg-elevated)',
                      cursor: 'pointer',
                      textAlign: 'left',
                      fontSize: '0.86rem',
                    }}
                  >
                    <span style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                      {done ? (
                        <CheckCircle2 size={15} color="var(--color-success)" />
                      ) : (
                        <PlayCircle size={15} color="var(--color-primary)" />
                      )}
                      <span>{lesson.title}</span>
                    </span>
                    <span style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)' }}>
                      {lesson.duration_minutes}m
                    </span>
                  </button>
                );
              })}
            </div>
          ))}
        </aside>

        {/* Lesson & Assessments */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', flex: 1 }}>
          <CoursePlayer
            lesson={activeLesson}
            isCompleted={activeLesson ? completedSet.has(activeLesson.lesson_id) : false}
            hasPrev={activeIndex > 0}
            hasNext={activeIndex >= 0 && activeIndex < flatLessons.length - 1}
            marking={marking}
            onPrev={() => setActiveLessonId(flatLessons[activeIndex - 1].lesson_id)}
            onNext={() => setActiveLessonId(flatLessons[activeIndex + 1].lesson_id)}
            onMarkComplete={handleMarkComplete}
          />

          <QuizPlayer quizzes={quizzes} />

          <AssignmentPanel
            assignments={assignments}
            onSubmitted={(assignmentId, sub) => {
              setAssignments((prev) =>
                prev.map((a) => (a.assignment_id === assignmentId ? { ...a, submission: sub } : a))
              );
            }}
          />
        </div>
      </div>
    </div>
  );
}
