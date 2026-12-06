import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, Bookmark } from 'lucide-react';
import { fetchSavedSkills, unsaveSkill } from '../services/skillService';
import { EmptyState, ErrorState, LoadingState } from '../components/common/StateFeedback';
import SkillCard from '../components/skills/SkillCard';

export default function SavedSkillsPage() {
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [savingId, setSavingId] = useState('');

  const loadSaved = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchSavedSkills();
      setSkills(data || []);
    } catch (err) {
      setError(err.message || 'Unable to load saved skills.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSaved();
  }, [loadSaved]);

  const handleRemove = async (skill) => {
    setSavingId(skill.skill_id);
    try {
      await unsaveSkill(skill.skill_id);
      setSkills((prev) => prev.filter((item) => item.skill_id !== skill.skill_id));
    } finally {
      setSavingId('');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <span className="badge badge-accent">
            <Bookmark size={13} />
            Saved Collection
          </span>
          <h1 style={{ fontSize: '1.75rem', marginTop: '0.35rem' }}>Your Saved Skills</h1>
        </div>
        <Link to="/dashboard/explore" className="btn btn-outline">
          <ArrowLeft size={16} />
          Explore More Skills
        </Link>
      </div>

      {loading ? (
        <LoadingState message="Loading your saved skills..." />
      ) : error ? (
        <ErrorState title="Could not load saved skills" message={error} onRetry={loadSaved} />
      ) : skills.length === 0 ? (
        <EmptyState
          title="No saved skills yet"
          description="Bookmark skills while exploring the catalog to keep them handy here."
          action={
            <Link to="/dashboard/explore" className="btn btn-primary">
              Explore Skills
            </Link>
          }
        />
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(270px, 1fr))',
            gap: '1.15rem',
          }}
        >
          {skills.map((skill) => (
            <SkillCard
              key={skill.skill_id}
              skill={skill}
              onToggleSave={handleRemove}
              savingId={savingId}
            />
          ))}
        </div>
      )}
    </div>
  );
}
