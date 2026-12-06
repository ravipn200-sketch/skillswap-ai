import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  ArrowLeft,
  Award,
  Bookmark,
  CheckCircle2,
  Target,
  Users,
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import {
  addSkillToLearning,
  addSkillToTeaching,
  fetchRelatedSkills,
  fetchSkillDetails,
  saveSkill,
  unsaveSkill,
} from '../services/skillService';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';
import SkillCard from '../components/skills/SkillCard';

export default function SkillDetailsPage() {
  const { skillId } = useParams();
  const { updateProfileState } = useAuth();

  const [skill, setSkill] = useState(null);
  const [related, setRelated] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [busyAction, setBusyAction] = useState('');
  const [feedback, setFeedback] = useState({ type: '', message: '' });

  const loadSkill = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [detailData, relatedData] = await Promise.all([
        fetchSkillDetails(skillId),
        fetchRelatedSkills(skillId, 3),
      ]);
      setSkill(detailData);
      setRelated(relatedData || []);
    } catch (err) {
      setError(err.message || 'Unable to load skill details.');
    } finally {
      setLoading(false);
    }
  }, [skillId]);

  useEffect(() => {
    loadSkill();
  }, [loadSkill]);

  const handleToggleSave = async () => {
    if (!skill) return;
    setBusyAction('save');
    setFeedback({ type: '', message: '' });
    try {
      if (skill.is_saved) {
        await unsaveSkill(skill.skill_id);
        setSkill((prev) => ({ ...prev, is_saved: false }));
        setFeedback({ type: 'success', message: 'Removed from your saved skills.' });
      } else {
        await saveSkill(skill.skill_id);
        setSkill((prev) => ({ ...prev, is_saved: true }));
        setFeedback({ type: 'success', message: 'Saved to your skills list.' });
      }
    } catch (err) {
      setFeedback({ type: 'error', message: err.message });
    } finally {
      setBusyAction('');
    }
  };

  const handleAddLearning = async () => {
    if (!skill) return;
    setBusyAction('learning');
    setFeedback({ type: '', message: '' });
    try {
      const updatedProfile = await addSkillToLearning(skill.skill_id, {
        priority: 'Medium',
      });
      updateProfileState(updatedProfile);
      setFeedback({ type: 'success', message: `Added "${skill.name}" to your learning goals.` });
    } catch (err) {
      setFeedback({ type: 'error', message: err.message });
    } finally {
      setBusyAction('');
    }
  };

  const handleAddTeaching = async () => {
    if (!skill) return;
    setBusyAction('teaching');
    setFeedback({ type: '', message: '' });
    try {
      const updatedProfile = await addSkillToTeaching(skill.skill_id, {
        proficiency_level: 'Intermediate',
      });
      updateProfileState(updatedProfile);
      setFeedback({ type: 'success', message: `Added "${skill.name}" to your teaching skills.` });
    } catch (err) {
      setFeedback({ type: 'error', message: err.message });
    } finally {
      setBusyAction('');
    }
  };

  if (loading) return <LoadingState message="Loading skill details..." />;
  if (error) return <ErrorState title="Skill unavailable" message={error} onRetry={loadSkill} />;
  if (!skill) return null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <Link
          to="/dashboard/explore"
          className="btn btn-outline"
          style={{ padding: '0.45rem 0.9rem', fontSize: '0.86rem' }}
        >
          <ArrowLeft size={16} />
          Return to Explore
        </Link>
      </div>

      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="card"
        style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', padding: '2rem' }}
      >
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', alignItems: 'center' }}>
          <span className="badge badge-accent">{skill.category}</span>
          {skill.subcategory && <span className="badge badge-secondary">{skill.subcategory}</span>}
          <span className="badge badge-secondary">{skill.difficulty_level}</span>
          {skill.is_verified ? (
            <span className="badge badge-success">
              <CheckCircle2 size={13} />
              Verified Skill
            </span>
          ) : (
            <span className="badge badge-warning">Pending Review</span>
          )}
        </div>

        <h1 style={{ fontSize: 'clamp(1.65rem, 3vw, 2.25rem)' }}>{skill.name}</h1>

        <p style={{ fontSize: '1.02rem', color: 'var(--color-text-muted)', maxWidth: '720px' }}>
          {skill.description}
        </p>

        {(skill.learner_count > 0 || skill.teacher_count > 0) && (
          <div style={{ display: 'flex', gap: '1.25rem', flexWrap: 'wrap', fontSize: '0.9rem', color: 'var(--color-primary)' }}>
            {skill.learner_count > 0 && (
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                <Users size={16} />
                <strong>{skill.learner_count}</strong> learners
              </span>
            )}
            {skill.teacher_count > 0 && (
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                <Award size={16} />
                <strong>{skill.teacher_count}</strong> teachers
              </span>
            )}
          </div>
        )}

        {feedback.message && (
          <div
            role="status"
            style={{
              padding: '0.8rem 1rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor:
                feedback.type === 'error' ? 'var(--color-danger-bg)' : 'var(--color-success-bg)',
              color: feedback.type === 'error' ? 'var(--color-danger)' : 'var(--color-success)',
              fontSize: '0.9rem',
              fontWeight: 600,
            }}
          >
            {feedback.message}
          </div>
        )}

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
          <button
            type="button"
            className="btn btn-primary"
            disabled={busyAction === 'learning'}
            onClick={handleAddLearning}
          >
            <Target size={16} />
            {busyAction === 'learning' ? 'Adding...' : 'Add to Learning Goals'}
          </button>

          <button
            type="button"
            className="btn btn-secondary"
            disabled={busyAction === 'teaching'}
            onClick={handleAddTeaching}
          >
            <Award size={16} />
            {busyAction === 'teaching' ? 'Adding...' : 'Add to Teaching Skills'}
          </button>

          <button
            type="button"
            className="btn btn-outline"
            disabled={busyAction === 'save'}
            onClick={handleToggleSave}
          >
            <Bookmark size={16} fill={skill.is_saved ? 'currentColor' : 'none'} />
            {skill.is_saved ? 'Saved' : 'Save Skill'}
          </button>
        </div>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(230px, 1fr))',
            gap: '1.1rem',
            paddingTop: '0.5rem',
          }}
        >
          <div style={{ padding: '1rem', borderRadius: 'var(--radius-md)', backgroundColor: 'var(--color-bg-elevated)' }}>
            <h2 style={{ fontSize: '1.02rem', marginBottom: '0.5rem' }}>Proficiency Levels</h2>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
              {(skill.supported_proficiency_levels || []).map((lvl) => (
                <span key={lvl} className="badge badge-accent">
                  {lvl}
                </span>
              ))}
            </div>
          </div>

          <div style={{ padding: '1rem', borderRadius: 'var(--radius-md)', backgroundColor: 'var(--color-bg-elevated)' }}>
            <h2 style={{ fontSize: '1.02rem', marginBottom: '0.5rem' }}>Prerequisites</h2>
            {skill.prerequisites?.length > 0 ? (
              <ul style={{ margin: 0, paddingLeft: '1.1rem', fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
                {skill.prerequisites.map((p) => (
                  <li key={p}>{p}</li>
                ))}
              </ul>
            ) : (
              <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
                No prior experience required.
              </p>
            )}
          </div>

          <div style={{ padding: '1rem', borderRadius: 'var(--radius-md)', backgroundColor: 'var(--color-bg-elevated)' }}>
            <h2 style={{ fontSize: '1.02rem', marginBottom: '0.5rem' }}>Learning Outcomes</h2>
            {skill.learning_outcomes?.length > 0 ? (
              <ul style={{ margin: 0, paddingLeft: '1.1rem', fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>
                {skill.learning_outcomes.map((o) => (
                  <li key={o}>{o}</li>
                ))}
              </ul>
            ) : (
              <p style={{ fontSize: '0.88rem', color: 'var(--color-text-muted)' }}>
                Build practical confidence through guided practice.
              </p>
            )}
          </div>
        </div>
      </motion.section>

      {related.length > 0 && (
        <section style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <h2 style={{ fontSize: '1.3rem' }}>Related Skills</h2>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
              gap: '1rem',
            }}
          >
            {related.map((item) => (
              <SkillCard key={item.skill_id} skill={item} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
