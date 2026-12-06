import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, HelpCircle, Sparkles } from 'lucide-react';
import {
  fetchAIQuizAttempts,
  generateAIQuiz,
  submitAIQuiz,
} from '../services/aiService';

export default function AIQuizGeneratorPage() {
  const [skillName, setSkillName] = useState('');
  const [topic, setTopic] = useState('');
  const [difficulty, setDifficulty] = useState('Beginner');
  const [numQuestions, setNumQuestions] = useState(4);

  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [attempts, setAttempts] = useState([]);
  const [generating, setGenerating] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchAIQuizAttempts()
      .then((list) => setAttempts(list || []))
      .catch(() => {});
  }, []);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setError('');
    setResult(null);
    setAnswers({});
    setGenerating(true);
    try {
      const q = await generateAIQuiz({
        skill_name: skillName,
        topic,
        difficulty,
        num_questions: Number(numQuestions) || 4,
      });
      setQuiz(q);
    } catch (err) {
      setError(err.message || 'Unable to generate quiz.');
    } finally {
      setGenerating(false);
    }
  };

  const handleSubmit = async () => {
    if (!quiz) return;
    setSubmitting(true);
    setError('');
    try {
      const res = await submitAIQuiz(quiz.quiz_id, answers);
      setResult(res);
      const updatedAttempts = await fetchAIQuizAttempts().catch(() => []);
      setAttempts(updatedAttempts);
    } catch (err) {
      setError(err.message || 'Unable to grade quiz.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <Link to="/dashboard/ai-assistant" className="btn btn-outline" style={{ padding: '0.45rem 0.9rem', fontSize: '0.86rem' }}>
          <ArrowLeft size={16} />
          Back to AI Tutor
        </Link>
      </div>

      <div>
        <span className="badge badge-accent">
          <HelpCircle size={13} />
          AI Practice Quiz
        </span>
        <h1 style={{ fontSize: '1.75rem', marginTop: '0.3rem' }}>AI Quiz Generator</h1>
      </div>

      {error && (
        <div role="alert" style={{ padding: '0.85rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.9rem' }}>
          {error}
        </div>
      )}

      <form onSubmit={handleGenerate} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))', gap: '0.85rem' }}>
          <input
            type="text"
            required
            className="form-input"
            placeholder="Skill or subject (e.g., Accounting, Guitar)"
            value={skillName}
            onChange={(e) => setSkillName(e.target.value)}
          />
          <input
            type="text"
            required
            className="form-input"
            placeholder="Specific topic (e.g., Balance Sheets)"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
          />
          <select className="form-input" value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
            <option value="Beginner">Beginner</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Advanced">Advanced</option>
          </select>
          <input
            type="number"
            min={1}
            max={15}
            className="form-input"
            value={numQuestions}
            onChange={(e) => setNumQuestions(e.target.value)}
          />
        </div>
        <button type="submit" className="btn btn-primary" disabled={generating} style={{ width: 'fit-content' }}>
          <Sparkles size={16} />
          {generating ? 'Generating Quiz...' : 'Generate Practice Quiz'}
        </button>
      </form>

      {quiz && (
        <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.1rem' }}>
          <h2 style={{ fontSize: '1.3rem' }}>{quiz.title}</h2>
          <p style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>{quiz.instructions}</p>

          {quiz.questions.map((q, idx) => (
            <div key={q.question_id} style={{ padding: '1rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-bg-elevated)', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              <strong>{idx + 1}. {q.prompt}</strong>
              {q.options?.length > 0 ? (
                q.options.map((opt) => (
                  <label key={opt} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer', fontSize: '0.9rem' }}>
                    <input
                      type="radio"
                      name={q.question_id}
                      checked={answers[q.question_id] === opt}
                      onChange={() => setAnswers({ ...answers, [q.question_id]: opt })}
                    />
                    <span>{opt}</span>
                  </label>
                ))
              ) : (
                <input
                  type="text"
                  className="form-input"
                  value={answers[q.question_id] || ''}
                  onChange={(e) => setAnswers({ ...answers, [q.question_id]: e.target.value })}
                />
              )}
              {result?.explanations?.[q.question_id] && (
                <div style={{ fontSize: '0.83rem', color: 'var(--color-primary)', marginTop: '0.25rem' }}>
                  <strong>Explanation:</strong> {result.explanations[q.question_id]}
                </div>
              )}
            </div>
          ))}

          {result && (
            <div style={{ padding: '0.9rem', borderRadius: 'var(--radius-sm)', backgroundColor: result.passed ? 'var(--color-success-bg)' : 'var(--color-warning-bg)', color: result.passed ? 'var(--color-success)' : 'var(--color-warning)', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <CheckCircle2 size={18} />
              Score: {result.score_percent}% ({result.correct_count}/{result.total_questions})
            </div>
          )}

          <button type="button" className="btn btn-primary" disabled={submitting} onClick={handleSubmit} style={{ width: 'fit-content' }}>
            {submitting ? 'Grading...' : 'Submit Quiz'}
          </button>
        </section>
      )}

      {attempts.length > 0 && (
        <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          <h2 style={{ fontSize: '1.2rem' }}>Recent Quiz Attempts</h2>
          {attempts.map((a) => (
            <div key={a.attempt_id} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.65rem 0.85rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-bg-elevated)' }}>
              <span><strong>{a.skill_name}</strong> — {a.topic}</span>
              <span className={`badge ${a.passed ? 'badge-success' : 'badge-warning'}`}>{a.score_percent}%</span>
            </div>
          ))}
        </section>
      )}
    </div>
  );
}
