import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, Save } from 'lucide-react';
import { fetchMatchingPreferences, updateMatchingPreferences } from '../services/matchingService';
import { DAYS_OF_WEEK, LANGUAGE_OPTIONS, PROFICIENCY_LEVELS } from '../utils/onboardingOptions';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';

export default function ExchangePreferencesPage() {
  const [prefs, setPrefs] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [savedMsg, setSavedMsg] = useState('');

  useEffect(() => {
    fetchMatchingPreferences()
      .then((data) => setPrefs(data))
      .catch((err) => setError(err.message || 'Unable to load preferences.'))
      .finally(() => setLoading(false));
  }, []);

  const toggleItem = (field, item) => {
    const list = prefs[field] || [];
    const next = list.includes(item) ? list.filter((i) => i !== item) : [...list, item];
    setPrefs({ ...prefs, [field]: next });
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg('');
    setError('');
    try {
      const updated = await updateMatchingPreferences({
        matching_enabled: prefs.matching_enabled,
        minimum_proficiency: prefs.minimum_proficiency,
        available_days: prefs.available_days,
        preferred_languages: prefs.preferred_languages,
        maximum_group_size: Number(prefs.maximum_group_size) || 4,
      });
      setPrefs(updated);
      setSavedMsg('Matching preferences saved.');
    } catch (err) {
      setError(err.message || 'Unable to save preferences.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingState message="Loading exchange preferences..." />;
  if (error && !prefs) return <ErrorState title="Could not load preferences" message={error} />;

  return (
    <div style={{ maxWidth: '720px', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <Link to="/dashboard/skill-exchange" className="btn btn-outline" style={{ padding: '0.45rem 0.9rem', fontSize: '0.86rem' }}>
          <ArrowLeft size={16} />
          Back to Skill Exchange
        </Link>
      </div>

      <form onSubmit={handleSave} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', padding: '2rem' }}>
        <h1 style={{ fontSize: '1.65rem' }}>Exchange &amp; Matching Preferences</h1>

        {savedMsg && (
          <div style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-success-bg)', color: 'var(--color-success)', fontWeight: 600 }}>
            {savedMsg}
          </div>
        )}

        <label style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={Boolean(prefs.matching_enabled)}
            onChange={(e) => setPrefs({ ...prefs, matching_enabled: e.target.checked })}
          />
          <span>Enable AI skill exchange matching</span>
        </label>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
          <div className="form-field">
            <label className="form-label">Minimum teacher proficiency</label>
            <select
              className="form-input"
              value={prefs.minimum_proficiency}
              onChange={(e) => setPrefs({ ...prefs, minimum_proficiency: e.target.value })}
            >
              {PROFICIENCY_LEVELS.map((lvl) => (
                <option key={lvl} value={lvl}>{lvl}</option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label className="form-label">Max circular group size</label>
            <select
              className="form-input"
              value={prefs.maximum_group_size}
              onChange={(e) => setPrefs({ ...prefs, maximum_group_size: Number(e.target.value) })}
            >
              {[3, 4, 5, 6].map((n) => (
                <option key={n} value={n}>{n} participants</option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-field">
          <span className="form-label">Available days</span>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
            {DAYS_OF_WEEK.map((day) => {
              const active = (prefs.available_days || []).includes(day);
              return (
                <button
                  key={day}
                  type="button"
                  onClick={() => toggleItem('available_days', day)}
                  className={`badge ${active ? 'badge-accent' : 'badge-secondary'}`}
                  style={{ border: active ? '1.5px solid var(--color-primary)' : 'none', cursor: 'pointer' }}
                >
                  {day}
                </button>
              );
            })}
          </div>
        </div>

        <div className="form-field">
          <span className="form-label">Preferred languages</span>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
            {LANGUAGE_OPTIONS.filter((l) => l !== 'Other').map((lang) => {
              const active = (prefs.preferred_languages || []).includes(lang);
              return (
                <button
                  key={lang}
                  type="button"
                  onClick={() => toggleItem('preferred_languages', lang)}
                  className={`badge ${active ? 'badge-accent' : 'badge-secondary'}`}
                  style={{ border: active ? '1.5px solid var(--color-primary)' : 'none', cursor: 'pointer' }}
                >
                  {lang}
                </button>
              );
            })}
          </div>
        </div>

        <button type="submit" className="btn btn-primary" disabled={saving} style={{ width: 'fit-content' }}>
          <Save size={16} />
          {saving ? 'Saving...' : 'Save Preferences'}
        </button>
      </form>
    </div>
  );
}
