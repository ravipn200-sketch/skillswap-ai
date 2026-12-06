import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { CheckCircle2, Map, Plus, Save, Sparkles } from 'lucide-react';
import {
  fetchRoadmapDetail,
  fetchRoadmaps,
  generateRoadmapProposal,
  saveRoadmap,
  updateRoadmap,
} from '../services/aiService';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';

export default function RoadmapPage() {
  const { roadmapId } = useParams();

  const [roadmaps, setRoadmaps] = useState([]);
  const [activeRoadmap, setActiveRoadmap] = useState(null);
  const [proposal, setProposal] = useState(null);

  const [skillName, setSkillName] = useState('');
  const [currentLevel, setCurrentLevel] = useState('Beginner');
  const [targetLevel, setTargetLevel] = useState('Intermediate');
  const [weeklyHours, setWeeklyHours] = useState(6);
  const [duration, setDuration] = useState('8 weeks');

  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const list = await fetchRoadmaps();
      setRoadmaps(list || []);
      if (roadmapId) {
        const detail = await fetchRoadmapDetail(roadmapId);
        setActiveRoadmap(detail);
      } else if (list?.length > 0) {
        setActiveRoadmap(list[0]);
      }
    } catch (err) {
      setError(err.message || 'Unable to load roadmaps.');
    } finally {
      setLoading(false);
    }
  }, [roadmapId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setError('');
    setGenerating(true);
    try {
      const res = await generateRoadmapProposal({
        skill_name: skillName,
        current_level: currentLevel,
        target_level: targetLevel,
        weekly_hours: Number(weeklyHours) || 6,
        estimated_duration: duration,
      });
      setProposal(res);
    } catch (err) {
      setError(err.message || 'Could not generate roadmap.');
    } finally {
      setGenerating(false);
    }
  };

  const handleSaveProposal = async () => {
    if (!proposal) return;
    setSaving(true);
    try {
      const saved = await saveRoadmap(proposal);
      setRoadmaps((prev) => [saved, ...prev]);
      setActiveRoadmap(saved);
      setProposal(null);
    } catch (err) {
      setError(err.message || 'Could not save roadmap.');
    } finally {
      setSaving(false);
    }
  };

  const handleToggleMilestone = async (milestoneId) => {
    if (!activeRoadmap) return;
    const nextMilestones = activeRoadmap.milestones.map((m) =>
      m.milestone_id === milestoneId
        ? { ...m, status: m.status === 'completed' ? 'pending' : 'completed' }
        : m
    );
    const updated = await updateRoadmap(activeRoadmap.roadmap_id, {
      milestones: nextMilestones,
    });
    setActiveRoadmap(updated);
    setRoadmaps((prev) =>
      prev.map((r) => (r.roadmap_id === updated.roadmap_id ? updated : r))
    );
  };

  if (loading) return <LoadingState message="Loading personalized roadmaps..." />;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <span className="badge badge-accent">
            <Map size={13} />
            Personalized Learning Roadmap
          </span>
          <h1 style={{ fontSize: '1.75rem', marginTop: '0.3rem' }}>AI Learning Roadmaps</h1>
        </div>
        <Link to="/dashboard/ai-assistant" className="btn btn-outline">
          Back to AI Tutor
        </Link>
      </div>

      {error && <ErrorState title="Roadmap notice" message={error} onRetry={loadData} />}

      {/* Generator Form */}
      <form onSubmit={handleGenerate} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <h2 style={{ fontSize: '1.2rem' }}>Generate a Custom Roadmap</h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))', gap: '0.85rem' }}>
          <input
            type="text"
            required
            className="form-input"
            placeholder="Any skill (e.g., Python, Photography, Cooking)"
            value={skillName}
            onChange={(e) => setSkillName(e.target.value)}
          />
          <select className="form-input" value={currentLevel} onChange={(e) => setCurrentLevel(e.target.value)}>
            <option value="Beginner">From: Beginner</option>
            <option value="Intermediate">From: Intermediate</option>
            <option value="Advanced">From: Advanced</option>
          </select>
          <select className="form-input" value={targetLevel} onChange={(e) => setTargetLevel(e.target.value)}>
            <option value="Intermediate">To: Intermediate</option>
            <option value="Advanced">To: Advanced</option>
            <option value="Expert">To: Expert</option>
          </select>
          <input
            type="number"
            min={1}
            max={60}
            className="form-input"
            value={weeklyHours}
            onChange={(e) => setWeeklyHours(e.target.value)}
            title="Weekly study hours"
          />
          <input
            type="text"
            className="form-input"
            value={duration}
            onChange={(e) => setDuration(e.target.value)}
            placeholder="Target duration"
          />
        </div>
        <button type="submit" className="btn btn-primary" disabled={generating} style={{ width: 'fit-content' }}>
          <Sparkles size={16} />
          {generating ? 'Generating Roadmap...' : 'Generate Proposal'}
        </button>
      </form>

      {/* Editable Proposal Preview */}
      {proposal && (
        <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', border: '2px solid var(--color-primary)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
            <h2 style={{ fontSize: '1.25rem' }}>
              Review &amp; Edit Proposal: {proposal.skill_name}
            </h2>
            <button type="button" className="btn btn-primary" disabled={saving} onClick={handleSaveProposal}>
              <Save size={15} />
              {saving ? 'Saving...' : 'Save Roadmap'}
            </button>
          </div>
          {proposal.milestones.map((m, idx) => (
            <div key={m.milestone_id} style={{ padding: '0.85rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-bg-elevated)', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              <input
                type="text"
                className="form-input"
                value={m.title}
                onChange={(e) => {
                  const next = [...proposal.milestones];
                  next[idx] = { ...m, title: e.target.value };
                  setProposal({ ...proposal, milestones: next });
                }}
              />
              <textarea
                rows={2}
                className="form-input"
                value={m.description}
                onChange={(e) => {
                  const next = [...proposal.milestones];
                  next[idx] = { ...m, description: e.target.value };
                  setProposal({ ...proposal, milestones: next });
                }}
              />
            </div>
          ))}
        </section>
      )}

      {/* Saved Roadmaps & Active Progress */}
      {roadmaps.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          {roadmaps.map((r) => (
            <button
              key={r.roadmap_id}
              type="button"
              className={`badge ${activeRoadmap?.roadmap_id === r.roadmap_id ? 'badge-accent' : 'badge-secondary'}`}
              style={{ border: 'none', cursor: 'pointer', padding: '0.45rem 0.85rem' }}
              onClick={() => setActiveRoadmap(r)}
            >
              {r.skill_name} ({r.progress_percentage}%)
            </button>
          ))}
        </div>
      )}

      {activeRoadmap && (
        <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
            <h2 style={{ fontSize: '1.3rem' }}>
              {activeRoadmap.skill_name} ({activeRoadmap.current_level} → {activeRoadmap.target_level})
            </h2>
            <span className="badge badge-success">{activeRoadmap.progress_percentage}% Complete</span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {activeRoadmap.milestones.map((m) => {
              const done = m.status === 'completed';
              return (
                <div
                  key={m.milestone_id}
                  style={{
                    padding: '1rem',
                    borderRadius: 'var(--radius-md)',
                    backgroundColor: done ? 'var(--color-success-bg)' : 'var(--color-bg-elevated)',
                    border: '1px solid var(--color-border)',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'flex-start',
                    gap: '1rem',
                  }}
                >
                  <div>
                    <strong style={{ color: 'var(--color-primary)' }}>{m.title}</strong>
                    <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)', marginTop: '0.25rem' }}>
                      {m.description}
                    </p>
                    {m.project && (
                      <div style={{ fontSize: '0.82rem', marginTop: '0.35rem' }}>
                        <strong>Project:</strong> {m.project}
                      </div>
                    )}
                  </div>
                  <button
                    type="button"
                    className={`btn ${done ? 'btn-secondary' : 'btn-outline'}`}
                    style={{ padding: '0.45rem 0.8rem', fontSize: '0.82rem', flexShrink: 0 }}
                    onClick={() => handleToggleMilestone(m.milestone_id)}
                  >
                    <CheckCircle2 size={15} />
                    {done ? 'Completed' : 'Mark Complete'}
                  </button>
                </div>
              );
            })}
          </div>
        </section>
      )}
    </div>
  );
}
