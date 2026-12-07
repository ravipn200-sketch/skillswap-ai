import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, ArrowRight, CheckCircle2, Save, ShieldCheck, ShieldAlert } from 'lucide-react';
import { checkInstructorEligibility, createCourse, submitOrPublishCourse } from '../services/courseService';
import { fetchSkillCategories, fetchSkills } from '../services/skillService';
import CurriculumBuilder from '../components/courses/CurriculumBuilder';

const STEPS = [
  'Basic Info',
  'Objectives',
  'Curriculum',
  'Pricing',
  'Preview & Publish',
];

export default function CourseCreationWizard() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [categories, setCategories] = useState([]);
  const [skills, setSkills] = useState([]);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [eligibility, setEligibility] = useState(null);

  const [form, setForm] = useState({
    title: '',
    short_description: '',
    full_description: '',
    thumbnail_url: '',
    category: 'Technology',
    skill_id: '',
    difficulty: 'Beginner',
    language: 'English',
    estimated_duration: '4 weeks',
    learning_outcomes_raw: '',
    prerequisites_raw: '',
    target_level: 'Beginner',
    sections: [
      {
        section_id: 'sec-1',
        title: 'Module 1: Foundations',
        lessons: [
          {
            lesson_id: 'les-1',
            title: 'Welcome & Course Overview',
            content_type: 'text',
            video_url: '',
            text_content: 'Welcome to this SWAPSPEAR course.',
            duration_minutes: 10,
            resources: [],
          },
        ],
      },
    ],
    is_free: true,
    price: 0,
    certificate_verification_code: '',
  });

  useEffect(() => {
    Promise.all([fetchSkillCategories(), fetchSkills({ limit: 50 })])
      .then(([cats, skillList]) => {
        setCategories(cats || []);
        const items = skillList?.items || [];
        setSkills(items);
        if (items.length > 0) {
          setForm((prev) => ({
            ...prev,
            skill_id: prev.skill_id || items[0].skill_id,
            category: prev.category || items[0].category,
          }));
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!form.skill_id) return;
    checkInstructorEligibility({
      skill_id: form.skill_id,
      ...(form.certificate_verification_code.trim()
        ? { certificate_verification_code: form.certificate_verification_code.trim() }
        : {}),
    })
      .then((res) => setEligibility(res))
      .catch(() => setEligibility(null));
  }, [form.skill_id, form.certificate_verification_code]);

  const handleSaveCourse = async (publishAction) => {
    setError('');
    setSaving(true);
    try {
      const payload = {
        title: form.title,
        short_description: form.short_description,
        full_description: form.full_description,
        thumbnail_url: form.thumbnail_url || null,
        category: form.category,
        skill_id: form.skill_id,
        difficulty: form.difficulty,
        language: form.language,
        estimated_duration: form.estimated_duration,
        target_level: form.target_level,
        learning_outcomes: form.learning_outcomes_raw
          .split('\n')
          .map((s) => s.trim())
          .filter(Boolean),
        prerequisites: form.prerequisites_raw
          .split('\n')
          .map((s) => s.trim())
          .filter(Boolean),
        sections: form.sections,
        is_free: form.is_free,
        price: form.is_free ? 0 : Number(form.price) || 0,
        certificate_verification_code: form.certificate_verification_code.trim() || null,
      };

      const created = await createCourse(payload);
      if (publishAction) {
        await submitOrPublishCourse(created.course_id, publishAction);
      }
      navigate('/dashboard/instructor', { replace: true });
    } catch (err) {
      setError(err.message || 'Unable to save course.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div style={{ maxWidth: '860px', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div>
        <span className="badge badge-accent">Instructor Studio</span>
        <h1 style={{ fontSize: '1.85rem', marginTop: '0.35rem' }}>Create a New Course</h1>
      </div>

      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', padding: '2rem' }}>
        {/* Stepper */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          {STEPS.map((label, idx) => {
            const num = idx + 1;
            const active = num === step;
            return (
              <button
                key={label}
                type="button"
                onClick={() => setStep(num)}
                className={`badge ${active ? 'badge-accent' : 'badge-secondary'}`}
                style={{
                  border: active ? '1.5px solid var(--color-primary)' : 'none',
                  cursor: 'pointer',
                  padding: '0.45rem 0.85rem',
                }}
              >
                {num}. {label}
              </button>
            );
          })}
        </div>

        {error && (
          <div role="alert" style={{ padding: '0.85rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.9rem' }}>
            {error}
          </div>
        )}

        {step === 1 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <h2 style={{ fontSize: '1.35rem' }}>Basic Information</h2>

            <div
              style={{
                padding: '0.85rem 1rem',
                borderRadius: '0.75rem',
                border: '1px solid var(--border)',
                background: eligibility?.creator_verified ? 'rgba(16, 185, 129, 0.08)' : 'rgba(245, 158, 11, 0.08)',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.55rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 600, fontSize: '0.92rem' }}>
                {eligibility?.creator_verified ? (
                  <ShieldCheck size={18} color="#10b981" />
                ) : (
                  <ShieldAlert size={18} color="#d97706" />
                )}
                <span>
                  {eligibility?.creator_verified
                    ? `Verified Creator (${eligibility.verification_method}${eligibility.verified_certificate_id ? ` • ${eligibility.verified_certificate_id}` : ''})`
                    : 'Creator & Certificate Verification Check'}
                </span>
              </div>
              <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', margin: 0 }}>
                {eligibility?.creator_verified
                  ? 'Your identity and skill certificate have been verified for course creation.'
                  : 'Enter a valid SWAPSPEAR Certificate ID or Verification Code for this skill to earn a Verified Creator badge.'}
              </p>
              <input
                type="text"
                className="form-input"
                placeholder="Optional: Certificate ID or verification code (e.g. SSAI-...)"
                value={form.certificate_verification_code}
                onChange={(e) => setForm({ ...form, certificate_verification_code: e.target.value })}
              />
            </div>

            <div className="form-field">
              <label className="form-label">Course title *</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g., Practical Python & FastAPI Engineering"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
              />
            </div>

            <div className="form-field">
              <label className="form-label">Short description *</label>
              <input
                type="text"
                className="form-input"
                placeholder="One-line summary for marketplace cards"
                value={form.short_description}
                onChange={(e) => setForm({ ...form, short_description: e.target.value })}
              />
            </div>

            <div className="form-field">
              <label className="form-label">Full description *</label>
              <textarea
                rows={4}
                className="form-input"
                placeholder="Describe what learners will build and master..."
                value={form.full_description}
                onChange={(e) => setForm({ ...form, full_description: e.target.value })}
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.9rem' }}>
              <div className="form-field">
                <label className="form-label">Associated catalog skill *</label>
                <select
                  className="form-input"
                  value={form.skill_id}
                  onChange={(e) => setForm({ ...form, skill_id: e.target.value })}
                >
                  {skills.map((s) => (
                    <option key={s.skill_id} value={s.skill_id}>
                      {s.name} ({s.category})
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-field">
                <label className="form-label">Category *</label>
                <select
                  className="form-input"
                  value={form.category}
                  onChange={(e) => setForm({ ...form, category: e.target.value })}
                >
                  {categories.map((c) => (
                    <option key={c.slug} value={c.name}>{c.name}</option>
                  ))}
                </select>
              </div>

              <div className="form-field">
                <label className="form-label">Difficulty</label>
                <select
                  className="form-input"
                  value={form.difficulty}
                  onChange={(e) => setForm({ ...form, difficulty: e.target.value })}
                >
                  <option value="Beginner">Beginner</option>
                  <option value="Intermediate">Intermediate</option>
                  <option value="Advanced">Advanced</option>
                  <option value="All Levels">All Levels</option>
                </select>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.9rem' }}>
              <div className="form-field">
                <label className="form-label">Language</label>
                <input
                  type="text"
                  className="form-input"
                  value={form.language}
                  onChange={(e) => setForm({ ...form, language: e.target.value })}
                />
              </div>

              <div className="form-field">
                <label className="form-label">Estimated duration</label>
                <input
                  type="text"
                  className="form-input"
                  value={form.estimated_duration}
                  onChange={(e) => setForm({ ...form, estimated_duration: e.target.value })}
                />
              </div>
            </div>
          </div>
        )}

        {step === 2 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <h2 style={{ fontSize: '1.35rem' }}>Learning Objectives</h2>
            <div className="form-field">
              <label className="form-label">Learning outcomes (one per line)</label>
              <textarea
                rows={4}
                className="form-input"
                placeholder="Build REST APIs&#10;Write automated tests"
                value={form.learning_outcomes_raw}
                onChange={(e) => setForm({ ...form, learning_outcomes_raw: e.target.value })}
              />
            </div>
            <div className="form-field">
              <label className="form-label">Prerequisites (one per line)</label>
              <textarea
                rows={3}
                className="form-input"
                placeholder="Basic programming familiarity"
                value={form.prerequisites_raw}
                onChange={(e) => setForm({ ...form, prerequisites_raw: e.target.value })}
              />
            </div>
          </div>
        )}

        {step === 3 && (
          <CurriculumBuilder
            sections={form.sections}
            onChange={(sections) => setForm({ ...form, sections })}
          />
        )}

        {step === 4 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <h2 style={{ fontSize: '1.35rem' }}>Pricing</h2>
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={form.is_free}
                onChange={(e) => setForm({ ...form, is_free: e.target.checked })}
              />
              <span>Offer this course for free</span>
            </label>
            {!form.is_free && (
              <div className="form-field" style={{ maxWidth: '240px' }}>
                <label className="form-label">Price (USD)</label>
                <input
                  type="number"
                  min={1}
                  className="form-input"
                  value={form.price}
                  onChange={(e) => setForm({ ...form, price: e.target.value })}
                />
              </div>
            )}
          </div>
        )}

        {step === 5 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <h2 style={{ fontSize: '1.35rem' }}>Preview &amp; Publish</h2>
            <div style={{ padding: '1.15rem', borderRadius: 'var(--radius-md)', backgroundColor: 'var(--color-bg-elevated)', border: '1px solid var(--color-border)', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              <strong style={{ fontSize: '1.15rem', color: 'var(--color-primary)' }}>{form.title || 'Untitled Course'}</strong>
              <p style={{ fontSize: '0.92rem', color: 'var(--color-text-muted)' }}>{form.short_description}</p>
              <div style={{ fontSize: '0.85rem' }}>
                <strong>Category:</strong> {form.category} &bull; <strong>Difficulty:</strong> {form.difficulty} &bull;{' '}
                <strong>Sections:</strong> {form.sections.length}
              </div>
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
              <button
                type="button"
                className="btn btn-outline"
                disabled={saving}
                onClick={() => handleSaveCourse(null)}
              >
                <Save size={16} />
                Save as Draft
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                disabled={saving}
                onClick={() => handleSaveCourse('submit_review')}
              >
                Submit for Review
              </button>
              <button
                type="button"
                className="btn btn-primary"
                disabled={saving}
                onClick={() => handleSaveCourse('publish')}
              >
                <CheckCircle2 size={16} />
                {saving ? 'Publishing...' : 'Publish Course'}
              </button>
            </div>
          </div>
        )}

        <div style={{ display: 'flex', justifyContent: 'space-between', paddingTop: '1rem', borderTop: '1px solid var(--color-border)' }}>
          <button
            type="button"
            className="btn btn-outline"
            disabled={step === 1}
            onClick={() => setStep((s) => Math.max(1, s - 1))}
          >
            <ArrowLeft size={16} />
            Back
          </button>
          {step < 5 && (
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => setStep((s) => Math.min(5, s + 1))}
            >
              Continue
              <ArrowRight size={16} />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
