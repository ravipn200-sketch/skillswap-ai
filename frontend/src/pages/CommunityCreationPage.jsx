import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowLeft, Plus } from 'lucide-react';
import { createCommunity } from '../services/communityService';
import { fetchSkillCategories } from '../services/skillService';

export default function CommunityCreationPage() {
  const navigate = useNavigate();
  const [categories, setCategories] = useState([]);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('Technology');
  const [visibility, setVisibility] = useState('public');
  const [rulesRaw, setRulesRaw] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchSkillCategories().then((c) => setCategories(c || [])).catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const created = await createCommunity({
        name,
        description,
        category,
        visibility,
        rules: rulesRaw.split('\n').map((s) => s.trim()).filter(Boolean),
      });
      navigate(`/dashboard/community/${created.community_id}`, { replace: true });
    } catch (err) {
      setError(err.message || 'Unable to create community.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ maxWidth: '640px', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <Link to="/dashboard/community" className="btn btn-outline" style={{ padding: '0.45rem 0.9rem', fontSize: '0.86rem' }}>
          <ArrowLeft size={16} /> Back to Communities
        </Link>
      </div>

      <form onSubmit={handleSubmit} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', padding: '2rem' }}>
        <h1 style={{ fontSize: '1.65rem' }}>Create a Learning Community</h1>

        {error && (
          <div role="alert" style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.88rem' }}>
            {error}
          </div>
        )}

        <div className="form-field">
          <label className="form-label">Community name *</label>
          <input type="text" required minLength={3} className="form-input" placeholder="e.g., Kannada Language Learners" value={name} onChange={(e) => setName(e.target.value)} />
        </div>

        <div className="form-field">
          <label className="form-label">Description *</label>
          <textarea rows={3} required minLength={10} className="form-input" placeholder="What will members learn and discuss here?" value={description} onChange={(e) => setDescription(e.target.value)} />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))', gap: '0.85rem' }}>
          <div className="form-field">
            <label className="form-label">Category *</label>
            <select className="form-input" value={category} onChange={(e) => setCategory(e.target.value)}>
              {categories.map((c) => <option key={c.slug} value={c.name}>{c.name}</option>)}
            </select>
          </div>
          <div className="form-field">
            <label className="form-label">Visibility</label>
            <select className="form-input" value={visibility} onChange={(e) => setVisibility(e.target.value)}>
              <option value="public">Public</option>
              <option value="private">Private</option>
              <option value="invite_only">Invite-only</option>
            </select>
          </div>
        </div>

        <div className="form-field">
          <label className="form-label">Community rules (optional, one per line)</label>
          <textarea rows={3} className="form-input" placeholder="Be respectful&#10;Share constructive feedback" value={rulesRaw} onChange={(e) => setRulesRaw(e.target.value)} />
        </div>

        <button type="submit" className="btn btn-primary" disabled={submitting} style={{ width: 'fit-content' }}>
          <Plus size={16} /> {submitting ? 'Creating...' : 'Create Community'}
        </button>
      </form>
    </div>
  );
}
