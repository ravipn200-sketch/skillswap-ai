import { useState } from 'react';
import { CheckCircle2, HelpCircle } from 'lucide-react';
import { submitQuiz } from '../../services/courseService';

export default function QuizPlayer({ quizzes = [] }) {
  const [answers, setAnswers] = useState({});
  const [results, setResults] = useState({});
  const [submittingId, setSubmittingId] = useState('');
  const [error, setError] = useState('');

  if (quizzes.length === 0) return null;

  const setAnswer = (quizId, questionId, value) => {
    setAnswers((prev) => ({
      ...prev,
      [quizId]: {
        ...(prev[quizId] || {}),
        [questionId]: value,
      },
    }));
  };

  const handleSubmit = async (quizId) => {
    setError('');
    setSubmittingId(quizId);
    try {
      const res = await submitQuiz(quizId, answers[quizId] || {});
      setResults((prev) => ({ ...prev, [quizId]: res }));
    } catch (err) {
      setError(err.message || 'Could not submit quiz.');
    } finally {
      setSubmittingId('');
    }
  };

  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <HelpCircle size={20} color="var(--color-primary)" />
        <h2 style={{ fontSize: '1.25rem' }}>Course Quizzes</h2>
      </div>

      {error && (
        <div style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.88rem' }}>
          {error}
        </div>
      )}

      {quizzes.map((quiz) => {
        const result = results[quiz.quiz_id];
        return (
          <div
            key={quiz.quiz_id}
            style={{
              padding: '1.15rem',
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'var(--color-bg-elevated)',
              border: '1px solid var(--color-border)',
              display: 'flex',
              flexDirection: 'column',
              gap: '1rem',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
              <h3 style={{ fontSize: '1.08rem' }}>{quiz.title}</h3>
              <span className="badge badge-secondary">Pass score: {quiz.pass_score}%</span>
            </div>

            {quiz.questions.map((q, idx) => (
              <div key={q.question_id} style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
                <strong style={{ fontSize: '0.94rem' }}>
                  {idx + 1}. {q.prompt}
                </strong>

                {q.options?.length > 0 ? (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
                    {q.options.map((opt) => {
                      const currentVal = answers[quiz.quiz_id]?.[q.question_id];
                      const isMulti = q.question_type === 'multiple_answer';
                      const checked = isMulti
                        ? Array.isArray(currentVal) && currentVal.includes(opt)
                        : currentVal === opt;

                      return (
                        <label
                          key={opt}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.5rem',
                            fontSize: '0.9rem',
                            cursor: 'pointer',
                          }}
                        >
                          <input
                            type={isMulti ? 'checkbox' : 'radio'}
                            name={`${quiz.quiz_id}-${q.question_id}`}
                            checked={checked}
                            onChange={() => {
                              if (isMulti) {
                                const arr = Array.isArray(currentVal) ? currentVal : [];
                                const next = arr.includes(opt)
                                  ? arr.filter((x) => x !== opt)
                                  : [...arr, opt];
                                setAnswer(quiz.quiz_id, q.question_id, next);
                              } else {
                                setAnswer(quiz.quiz_id, q.question_id, opt);
                              }
                            }}
                          />
                          <span>{opt}</span>
                        </label>
                      );
                    })}
                  </div>
                ) : (
                  <input
                    type="text"
                    className="form-input"
                    placeholder="Type your answer..."
                    value={answers[quiz.quiz_id]?.[q.question_id] || ''}
                    onChange={(e) => setAnswer(quiz.quiz_id, q.question_id, e.target.value)}
                  />
                )}

                {result?.explanations?.[q.question_id] && (
                  <p style={{ fontSize: '0.82rem', color: 'var(--color-primary)', marginTop: '0.2rem' }}>
                    <strong>Explanation:</strong> {result.explanations[q.question_id]}
                  </p>
                )}
              </div>
            ))}

            {result && (
              <div
                style={{
                  padding: '0.85rem 1rem',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: result.passed ? 'var(--color-success-bg)' : 'var(--color-warning-bg)',
                  color: result.passed ? 'var(--color-success)' : 'var(--color-warning)',
                  fontWeight: 600,
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                }}
              >
                <CheckCircle2 size={18} />
                Score: {result.score_percent}% ({result.correct_count}/{result.total_questions}) —{' '}
                {result.passed ? 'Passed' : 'Keep practicing'}
              </div>
            )}

            <button
              type="button"
              className="btn btn-primary"
              style={{ width: 'fit-content' }}
              disabled={submittingId === quiz.quiz_id}
              onClick={() => handleSubmit(quiz.quiz_id)}
            >
              {submittingId === quiz.quiz_id ? 'Grading...' : 'Submit Quiz'}
            </button>
          </div>
        );
      })}
    </section>
  );
}
