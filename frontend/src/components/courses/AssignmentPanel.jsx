import { useState } from 'react';
import { ClipboardList, Send } from 'lucide-react';
import { submitAssignment } from '../../services/courseService';

export default function AssignmentPanel({ assignments = [], onSubmitted }) {
  const [responses, setResponses] = useState({});
  const [files, setFiles] = useState({});
  const [submittingId, setSubmittingId] = useState('');
  const [error, setError] = useState('');

  if (assignments.length === 0) return null;

  const handleSubmit = async (assignment) => {
    setError('');
    setSubmittingId(assignment.assignment_id);
    try {
      const file = files[assignment.assignment_id];
      const result = await submitAssignment(assignment.assignment_id, {
        text_response: responses[assignment.assignment_id] || '',
        file_name: file ? file.name : null,
        file_size_bytes: file ? file.size : null,
      });
      onSubmitted(assignment.assignment_id, result);
    } catch (err) {
      setError(err.message || 'Unable to submit assignment.');
    } finally {
      setSubmittingId('');
    }
  };

  return (
    <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <ClipboardList size={20} color="var(--color-primary)" />
        <h2 style={{ fontSize: '1.25rem' }}>Assignments</h2>
      </div>

      {error && (
        <div style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.88rem' }}>
          {error}
        </div>
      )}

      {assignments.map((item) => (
        <div
          key={item.assignment_id}
          style={{
            padding: '1.1rem',
            borderRadius: 'var(--radius-md)',
            backgroundColor: 'var(--color-bg-elevated)',
            border: '1px solid var(--color-border)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.75rem',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
            <h3 style={{ fontSize: '1.05rem' }}>{item.title}</h3>
            {item.submission && (
              <span className="badge badge-success">{item.submission.status}</span>
            )}
          </div>

          <p style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>{item.instructions}</p>

          <textarea
            rows={3}
            className="form-input"
            placeholder="Write your assignment response..."
            value={responses[item.assignment_id] ?? item.submission?.text_response ?? ''}
            onChange={(e) =>
              setResponses((prev) => ({ ...prev, [item.assignment_id]: e.target.value }))
            }
          />

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
            <input
              type="file"
              accept={(item.accepted_file_types || []).join(',')}
              onChange={(e) =>
                setFiles((prev) => ({ ...prev, [item.assignment_id]: e.target.files?.[0] || null }))
              }
            />
            <button
              type="button"
              className="btn btn-primary"
              disabled={submittingId === item.assignment_id}
              onClick={() => handleSubmit(item)}
            >
              <Send size={15} />
              {submittingId === item.assignment_id ? 'Submitting...' : 'Submit Assignment'}
            </button>
          </div>
        </div>
      ))}
    </section>
  );
}
