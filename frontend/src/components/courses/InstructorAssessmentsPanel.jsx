import { useState } from 'react';
import { ClipboardList, HelpCircle, Plus, Trash2, X } from 'lucide-react';
import { createAssignment, createQuiz } from '../../services/courseService';

function newQuestion() {
  return {
    question_type: 'multiple_choice',
    prompt: '',
    options_raw: 'Option A, Option B, Option C',
    correct_raw: 'Option A',
    explanation: '',
  };
}

export default function InstructorAssessmentsPanel({ course, onClose }) {
  const [tab, setTab] = useState('quiz');
  const [statusMsg, setStatusMsg] = useState('');
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  // Quiz state
  const [quizTitle, setQuizTitle] = useState('');
  const [passScore, setPassScore] = useState(70);
  const [questions, setQuestions] = useState([newQuestion()]);

  // Assignment state
  const [assignTitle, setAssignTitle] = useState('');
  const [assignInstructions, setAssignInstructions] = useState('');
  const [dueDate, setDueDate] = useState('');
  const [acceptedTypes, setAcceptedTypes] = useState('.pdf, .txt, .zip');

  const handleCreateQuiz = async (e) => {
    e.preventDefault();
    setError('');
    setStatusMsg('');
    setSaving(true);
    try {
      const formattedQuestions = questions.map((q) => ({
        question_type: q.question_type,
        prompt: q.prompt,
        options:
          q.question_type === 'short_answer'
            ? []
            : q.question_type === 'true_false'
              ? ['True', 'False']
              : q.options_raw.split(',').map((s) => s.trim()).filter(Boolean),
        correct_answers: q.correct_raw.split(',').map((s) => s.trim()).filter(Boolean),
        explanation: q.explanation,
      }));
      await createQuiz(course.course_id, {
        title: quizTitle,
        pass_score: Number(passScore) || 70,
        questions: formattedQuestions,
      });
      setStatusMsg(`Quiz "${quizTitle}" created for ${course.title}.`);
      setQuizTitle('');
      setQuestions([newQuestion()]);
    } catch (err) {
      setError(err.message || 'Unable to create quiz.');
    } finally {
      setSaving(false);
    }
  };

  const handleCreateAssignment = async (e) => {
    e.preventDefault();
    setError('');
    setStatusMsg('');
    setSaving(true);
    try {
      await createAssignment({
        course_id: course.course_id,
        title: assignTitle,
        instructions: assignInstructions,
        due_date: dueDate ? new Date(dueDate).toISOString() : null,
        accepted_file_types: acceptedTypes
          .split(',')
          .map((t) => t.trim())
          .filter(Boolean),
      });
      setStatusMsg(`Assignment "${assignTitle}" created for ${course.title}.`);
      setAssignTitle('');
      setAssignInstructions('');
    } catch (err) {
      setError(err.message || 'Unable to create assignment.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <span className="badge badge-accent">Assessments Studio</span>
          <h2 style={{ fontSize: '1.25rem', marginTop: '0.25rem' }}>{course.title}</h2>
        </div>
        <button type="button" className="btn btn-outline" style={{ padding: '0.35rem' }} onClick={onClose} aria-label="Close assessments studio">
          <X size={16} />
        </button>
      </div>

      <div style={{ display: 'flex', gap: '0.6rem' }}>
        <button
          type="button"
          className={`btn ${tab === 'quiz' ? 'btn-primary' : 'btn-outline'}`}
          onClick={() => setTab('quiz')}
        >
          <HelpCircle size={15} />
          Create Quiz
        </button>
        <button
          type="button"
          className={`btn ${tab === 'assignment' ? 'btn-primary' : 'btn-outline'}`}
          onClick={() => setTab('assignment')}
        >
          <ClipboardList size={15} />
          Create Assignment
        </button>
      </div>

      {statusMsg && (
        <div role="status" style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-success-bg)', color: 'var(--color-success)', fontSize: '0.88rem', fontWeight: 600 }}>
          {statusMsg}
        </div>
      )}
      {error && (
        <div role="alert" style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.88rem' }}>
          {error}
        </div>
      )}

      {tab === 'quiz' ? (
        <form onSubmit={handleCreateQuiz} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.85rem' }}>
            <div className="form-field">
              <label className="form-label">Quiz title *</label>
              <input type="text" required className="form-input" value={quizTitle} onChange={(e) => setQuizTitle(e.target.value)} placeholder="e.g., Module 1 Check" />
            </div>
            <div className="form-field">
              <label className="form-label">Pass score (%)</label>
              <input type="number" min={1} max={100} className="form-input" value={passScore} onChange={(e) => setPassScore(e.target.value)} />
            </div>
          </div>

          {questions.map((q, idx) => (
            <div key={idx} style={{ padding: '0.9rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-bg-elevated)', border: '1px solid var(--color-border)', display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <strong>Question {idx + 1}</strong>
                {questions.length > 1 && (
                  <button type="button" className="btn btn-outline" style={{ padding: '0.3rem' }} onClick={() => setQuestions(questions.filter((_, i) => i !== idx))}>
                    <Trash2 size={14} />
                  </button>
                )}
              </div>

              <select
                className="form-input"
                value={q.question_type}
                onChange={(e) => {
                  const next = [...questions];
                  next[idx] = { ...q, question_type: e.target.value };
                  setQuestions(next);
                }}
              >
                <option value="multiple_choice">Multiple Choice</option>
                <option value="multiple_answer">Multiple Answer</option>
                <option value="true_false">True / False</option>
                <option value="short_answer">Short Answer</option>
              </select>

              <input
                type="text"
                required
                className="form-input"
                placeholder="Question prompt *"
                value={q.prompt}
                onChange={(e) => {
                  const next = [...questions];
                  next[idx] = { ...q, prompt: e.target.value };
                  setQuestions(next);
                }}
              />

              {q.question_type !== 'short_answer' && q.question_type !== 'true_false' && (
                <input
                  type="text"
                  className="form-input"
                  placeholder="Options (comma-separated)"
                  value={q.options_raw}
                  onChange={(e) => {
                    const next = [...questions];
                    next[idx] = { ...q, options_raw: e.target.value };
                    setQuestions(next);
                  }}
                />
              )}

              <input
                type="text"
                required
                className="form-input"
                placeholder="Correct answer(s) (comma-separated)"
                value={q.correct_raw}
                onChange={(e) => {
                  const next = [...questions];
                  next[idx] = { ...q, correct_raw: e.target.value };
                  setQuestions(next);
                }}
              />

              <input
                type="text"
                className="form-input"
                placeholder="Explanation shown after submission"
                value={q.explanation}
                onChange={(e) => {
                  const next = [...questions];
                  next[idx] = { ...q, explanation: e.target.value };
                  setQuestions(next);
                }}
              />
            </div>
          ))}

          <div style={{ display: 'flex', gap: '0.65rem', flexWrap: 'wrap' }}>
            <button type="button" className="btn btn-outline" onClick={() => setQuestions([...questions, newQuestion()])}>
              <Plus size={15} />
              Add Question
            </button>
            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? 'Saving Quiz...' : 'Save Quiz'}
            </button>
          </div>
        </form>
      ) : (
        <form onSubmit={handleCreateAssignment} style={{ display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
          <div className="form-field">
            <label className="form-label">Assignment title *</label>
            <input type="text" required className="form-input" value={assignTitle} onChange={(e) => setAssignTitle(e.target.value)} placeholder="e.g., Build Your First Component" />
          </div>
          <div className="form-field">
            <label className="form-label">Instructions *</label>
            <textarea rows={3} required className="form-input" value={assignInstructions} onChange={(e) => setAssignInstructions(e.target.value)} placeholder="Describe deliverables and grading criteria..." />
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.85rem' }}>
            <div className="form-field">
              <label className="form-label">Deadline (optional)</label>
              <input type="date" className="form-input" value={dueDate} onChange={(e) => setDueDate(e.target.value)} />
            </div>
            <div className="form-field">
              <label className="form-label">Accepted file types</label>
              <input type="text" className="form-input" value={acceptedTypes} onChange={(e) => setAcceptedTypes(e.target.value)} />
            </div>
          </div>
          <button type="submit" className="btn btn-primary" disabled={saving} style={{ width: 'fit-content' }}>
            {saving ? 'Creating...' : 'Create Assignment'}
          </button>
        </form>
      )}
    </section>
  );
}
