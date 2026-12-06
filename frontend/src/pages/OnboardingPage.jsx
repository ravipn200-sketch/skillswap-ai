import { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import { ArrowLeft, ArrowRight, CheckCircle2, Sparkles } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import {
  completeOnboarding,
  fetchProfile,
  saveProfileProgress,
} from '../services/profileService';
import { ErrorState, LoadingState } from '../components/common/StateFeedback';
import OnboardingProgress from '../components/onboarding/OnboardingProgress';
import Step1PersonalProfile from '../components/onboarding/Step1PersonalProfile';
import Step2Interests from '../components/onboarding/Step2Interests';
import Step3TeachingSkills from '../components/onboarding/Step3TeachingSkills';
import Step4LearningGoals from '../components/onboarding/Step4LearningGoals';
import Step5Languages from '../components/onboarding/Step5Languages';
import Step6Availability from '../components/onboarding/Step6Availability';
import Step7LearningPreferences from '../components/onboarding/Step7LearningPreferences';

function getBrowserTimezone() {
  try {
    return Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC';
  } catch {
    return 'UTC';
  }
}

export default function OnboardingPage() {
  const { user, updateProfileState } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const requestedStep = Number(searchParams.get('step'));

  const [step, setStep] = useState(1);
  const [highestStep, setHighestStep] = useState(1);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState('');
  const [stepError, setStepError] = useState('');
  const [saving, setSaving] = useState(false);

  const [form, setForm] = useState({
    full_name: user?.full_name || '',
    profile_image: user?.profile_image || null,
    biography: '',
    country: '',
    city: '',
    education: '',
    profession: '',
    interests: [],
    teaching_skills: [],
    learning_goals: [],
    languages: [],
    availability: {
      days: [],
      time_slots: [],
      timezone: getBrowserTimezone(),
      weekly_hours: 5,
      session_duration: '60 minutes',
    },
    learning_preferences: {
      formats: [],
      experience_preference: '',
      preferred_session_duration: '60 minutes',
      learning_goals_summary: '',
    },
  });

  const loadSavedProfile = async () => {
    setLoading(true);
    setLoadError('');
    try {
      const saved = await fetchProfile();
      if (saved) {
        const resumeStep =
          requestedStep >= 1 && requestedStep <= 7
            ? requestedStep
            : Math.min(7, Math.max(1, saved.current_step || 1));
        setStep(resumeStep);
        setHighestStep(saved.onboarding_completed ? 7 : Math.max(resumeStep, saved.current_step || 1));
        setForm({
          full_name: saved.full_name || user?.full_name || '',
          profile_image: saved.profile_image ?? user?.profile_image ?? null,
          biography: saved.biography || '',
          country: saved.country || '',
          city: saved.city || '',
          education: saved.education || '',
          profession: saved.profession || '',
          interests: saved.interests || [],
          teaching_skills: saved.teaching_skills || [],
          learning_goals: saved.learning_goals || [],
          languages: saved.languages || [],
          availability: {
            days: saved.availability?.days || [],
            time_slots: saved.availability?.time_slots || [],
            timezone:
              saved.availability?.timezone && saved.availability.timezone !== 'UTC'
                ? saved.availability.timezone
                : getBrowserTimezone(),
            weekly_hours: saved.availability?.weekly_hours || 5,
            session_duration: saved.availability?.session_duration || '60 minutes',
          },
          learning_preferences: {
            formats: saved.learning_preferences?.formats || [],
            experience_preference: saved.learning_preferences?.experience_preference || '',
            preferred_session_duration:
              saved.learning_preferences?.preferred_session_duration || '60 minutes',
            learning_goals_summary: saved.learning_preferences?.learning_goals_summary || '',
          },
        });
      }
    } catch (err) {
      setLoadError(err.message || 'Unable to load your onboarding progress.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSavedProfile();
  }, []);

  const validateCurrentStep = () => {
    if (step === 1) {
      if ((form.full_name || '').trim().length < 2) {
        return 'Full name must be at least 2 characters.';
      }
      if (!(form.biography || '').trim()) {
        return 'Please enter a short biography.';
      }
      if (!(form.country || '').trim()) {
        return 'Please enter your country.';
      }
    }
    if (step === 2 && form.interests.length === 0) {
      return 'Please select at least one learning interest.';
    }
    if (step === 4 && form.learning_goals.length === 0) {
      return 'Please add at least one skill you want to learn.';
    }
    if (step === 5 && form.languages.length === 0) {
      return 'Please select at least one language.';
    }
    if (step === 6) {
      if (!form.availability.days || form.availability.days.length === 0) {
        return 'Please select at least one available day.';
      }
      if (!form.availability.timezone) {
        return 'Please select your time zone.';
      }
    }
    if (step === 7 && (!form.learning_preferences.formats || form.learning_preferences.formats.length === 0)) {
      return 'Please select at least one learning preference.';
    }
    return '';
  };

  const handleContinue = async () => {
    const validationMsg = validateCurrentStep();
    if (validationMsg) {
      setStepError(validationMsg);
      return;
    }

    setStepError('');
    setSaving(true);
    try {
      if (step < 7) {
        const nextStep = step + 1;
        const updated = await saveProfileProgress({
          ...form,
          current_step: Math.max(nextStep, highestStep),
        });
        updateProfileState(updated);
        setStep(nextStep);
        setHighestStep((prev) => Math.max(prev, nextStep));
      } else {
        const completed = await completeOnboarding({
          ...form,
          current_step: 7,
        });
        updateProfileState(completed);
        navigate('/dashboard', { replace: true });
      }
    } catch (err) {
      setStepError(err.message || 'Unable to save progress.');
    } finally {
      setSaving(false);
    }
  };

  const handleBack = () => {
    setStepError('');
    setStep((prev) => Math.max(1, prev - 1));
  };

  if (loading) {
    return (
      <div className="container" style={{ maxWidth: '820px', paddingTop: '2rem' }}>
        <LoadingState message="Restoring your onboarding progress..." />
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="container" style={{ maxWidth: '820px', paddingTop: '2rem' }}>
        <ErrorState title="Could not load onboarding" message={loadError} onRetry={loadSavedProfile} />
      </div>
    );
  }

  return (
    <div className="container" style={{ maxWidth: '840px', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
        <span className="badge badge-accent" style={{ width: 'fit-content' }}>
          <Sparkles size={14} />
          Student Onboarding
        </span>
        <h1 style={{ fontSize: '1.85rem' }}>Personalize your SkillSwap AI journey</h1>
      </div>

      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem', padding: '2rem' }}>
        <OnboardingProgress
          currentStep={step}
          highestStep={highestStep}
          onStepSelect={(target) => {
            setStepError('');
            setStep(target);
          }}
        />

        {stepError && (
          <div
            role="alert"
            style={{
              padding: '0.85rem 1rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--color-danger-bg)',
              color: 'var(--color-danger)',
              fontSize: '0.9rem',
              fontWeight: 500,
            }}
          >
            {stepError}
          </div>
        )}

        <AnimatePresence mode="wait">
          <motion.div
            key={step}
            initial={{ opacity: 0, x: 12 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -12 }}
            transition={{ duration: 0.2 }}
          >
            {step === 1 && (
              <Step1PersonalProfile
                data={form}
                onChange={(patch) => setForm((prev) => ({ ...prev, ...patch }))}
              />
            )}
            {step === 2 && (
              <Step2Interests
                interests={form.interests}
                onChange={(interests) => setForm((prev) => ({ ...prev, interests }))}
              />
            )}
            {step === 3 && (
              <Step3TeachingSkills
                skills={form.teaching_skills}
                onChange={(teaching_skills) => setForm((prev) => ({ ...prev, teaching_skills }))}
              />
            )}
            {step === 4 && (
              <Step4LearningGoals
                goals={form.learning_goals}
                onChange={(learning_goals) => setForm((prev) => ({ ...prev, learning_goals }))}
              />
            )}
            {step === 5 && (
              <Step5Languages
                languages={form.languages}
                onChange={(languages) => setForm((prev) => ({ ...prev, languages }))}
              />
            )}
            {step === 6 && (
              <Step6Availability
                availability={form.availability}
                onChange={(availability) => setForm((prev) => ({ ...prev, availability }))}
              />
            )}
            {step === 7 && (
              <Step7LearningPreferences
                preferences={form.learning_preferences}
                onChange={(learning_preferences) =>
                  setForm((prev) => ({ ...prev, learning_preferences }))
                }
              />
            )}
          </motion.div>
        </AnimatePresence>

        {/* Navigation Footer */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '1rem',
            paddingTop: '1rem',
            borderTop: '1px solid var(--color-border)',
          }}
        >
          <button
            type="button"
            className="btn btn-outline"
            onClick={handleBack}
            disabled={step === 1 || saving}
          >
            <ArrowLeft size={16} />
            Back
          </button>

          <button
            type="button"
            className="btn btn-primary"
            onClick={handleContinue}
            disabled={saving}
          >
            {saving ? (
              'Saving...'
            ) : step < 7 ? (
              <>
                Save &amp; Continue
                <ArrowRight size={16} />
              </>
            ) : (
              <>
                Complete Onboarding
                <CheckCircle2 size={16} />
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
