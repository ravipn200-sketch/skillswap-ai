import { useCallback, useEffect, useMemo, useState } from 'react';
import { useNavigate, useOutletContext } from 'react-router-dom';
import { BookOpen, CheckCircle2, Clock, Target, X } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import {
  fetchDashboardActivity,
  fetchDashboardOverview,
  fetchDashboardRecommendations,
} from '../services/dashboardService';
import { ErrorState } from '../components/common/StateFeedback';
import DashboardSkeleton from '../components/dashboard/DashboardSkeleton';
import WelcomeBanner from '../components/dashboard/WelcomeBanner';
import StatCard from '../components/dashboard/StatCard';
import ContinueLearning from '../components/dashboard/ContinueLearning';
import RecommendedCourses from '../components/dashboard/RecommendedCourses';
import MySkills from '../components/dashboard/MySkills';
import LearningActivityChart from '../components/dashboard/LearningActivityChart';
import RoadmapPreview from '../components/dashboard/RoadmapPreview';
import UpcomingSessions from '../components/dashboard/UpcomingSessions';
import NotificationPanel from '../components/dashboard/NotificationPanel';

export default function DashboardPage() {
  const { profile } = useAuth();
  const navigate = useNavigate();
  const {
    searchQuery = '',
    notificationsOpen = false,
    setNotificationsOpen,
    setUnreadCount,
  } = useOutletContext() || {};

  const [overview, setOverview] = useState(null);
  const [activity, setActivity] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedCourse, setSelectedCourse] = useState(null);

  useEffect(() => {
    if (profile && !profile.onboarding_completed) {
      navigate('/onboarding', { replace: true });
    }
  }, [profile, navigate]);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const [overviewData, activityData, recData] = await Promise.all([
        fetchDashboardOverview(),
        fetchDashboardActivity(),
        fetchDashboardRecommendations(),
      ]);
      setOverview(overviewData);
      setActivity(activityData);
      setRecommendations(recData);
      if (setUnreadCount) {
        setUnreadCount(overviewData?.unread_notifications_count || 0);
      }
    } catch (err) {
      setError(err.message || 'Unable to load your student dashboard.');
    } finally {
      setLoading(false);
    }
  }, [setUnreadCount]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const q = searchQuery.trim().toLowerCase();

  const filteredEnrolled = useMemo(() => {
    const list = overview?.enrolled_courses || [];
    if (!q) return list;
    return list.filter(
      (c) =>
        c.title.toLowerCase().includes(q) ||
        c.instructor.toLowerCase().includes(q)
    );
  }, [overview, q]);

  const filteredRecommended = useMemo(() => {
    const list = recommendations?.courses || [];
    if (!q) return list;
    return list.filter(
      (c) =>
        c.title.toLowerCase().includes(q) ||
        c.category.toLowerCase().includes(q) ||
        c.description.toLowerCase().includes(q)
    );
  }, [recommendations, q]);

  if (loading) {
    return <DashboardSkeleton />;
  }

  if (error) {
    return (
      <ErrorState
        title="Could not load dashboard"
        message={error}
        onRetry={loadDashboard}
      />
    );
  }

  const stats = overview?.stats || {};

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {notificationsOpen && (
        <div style={{ position: 'relative' }}>
          <button
            type="button"
            className="btn btn-outline"
            style={{
              position: 'absolute',
              top: '1rem',
              right: '1rem',
              padding: '0.3rem 0.6rem',
              fontSize: '0.78rem',
            }}
            onClick={() => setNotificationsOpen && setNotificationsOpen(false)}
          >
            Close
          </button>
          <NotificationPanel
            notifications={overview?.notifications || []}
            unreadCount={overview?.unread_notifications_count || 0}
          />
        </div>
      )}

      <WelcomeBanner
        fullName={overview?.full_name}
        profileCompletion={overview?.profile_completion ?? 0}
      />

      {/* Statistics Cards */}
      <section
        aria-label="Learning statistics"
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
          gap: '1rem',
        }}
      >
        <StatCard
          icon={BookOpen}
          label="Enrolled Courses"
          value={stats.enrolled_courses ?? 0}
          helper={stats.enrolled_courses ? 'Active enrollments' : 'No courses enrolled yet'}
          tone="accent"
        />
        <StatCard
          icon={Clock}
          label="Learning Hours"
          value={stats.has_activity_data ? `${stats.learning_hours}h` : '0h'}
          helper={stats.has_activity_data ? 'Logged this week' : 'No activity logged yet'}
          tone="coral"
        />
        <StatCard
          icon={Target}
          label="Skills Developing"
          value={stats.skills_developing ?? 0}
          helper="From your learning goals"
          tone="primary"
        />
        <StatCard
          icon={CheckCircle2}
          label="Completed Activities"
          value={stats.completed_activities ?? 0}
          helper={stats.has_activity_data ? 'Recorded sessions' : 'No completed activities yet'}
          tone="accent"
        />
      </section>

      {/* Main Content Grid */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
          gap: '1.5rem',
          alignItems: 'start',
        }}
      >
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', gridColumn: 'span 1' }}>
          <ContinueLearning courses={filteredEnrolled} />
          <LearningActivityChart activity={activity} />
          <MySkills
            teachingSkills={overview?.teaching_skills || []}
            learningGoals={overview?.learning_goals || []}
          />
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <RoadmapPreview roadmap={overview?.roadmap} />
          <UpcomingSessions sessions={overview?.upcoming_sessions || []} />
          {!notificationsOpen && (
            <NotificationPanel
              notifications={overview?.notifications || []}
              unreadCount={overview?.unread_notifications_count || 0}
            />
          )}
        </div>
      </div>

      <RecommendedCourses
        courses={filteredRecommended}
        isDemo={Boolean(recommendations?.is_demo)}
        onViewCourse={(course) => setSelectedCourse(course)}
      />

      {/* Course Preview Modal */}
      {selectedCourse && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={selectedCourse.title}
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(23, 63, 58, 0.45)',
            display: 'grid',
            placeItems: 'center',
            padding: '1rem',
            zIndex: 80,
          }}
          onClick={() => setSelectedCourse(null)}
        >
          <div
            className="card"
            style={{ maxWidth: '500px', width: '100%', display: 'flex', flexDirection: 'column', gap: '1rem' }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '1rem' }}>
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                <span className="badge badge-accent">{selectedCourse.category}</span>
                <span className="badge badge-secondary">{selectedCourse.difficulty}</span>
                {selectedCourse.is_demo && <span className="badge badge-warning">Demo Course</span>}
              </div>
              <button
                type="button"
                className="btn btn-outline"
                style={{ padding: '0.35rem' }}
                onClick={() => setSelectedCourse(null)}
                aria-label="Close course preview"
              >
                <X size={16} />
              </button>
            </div>

            <h2 style={{ fontSize: '1.35rem' }}>{selectedCourse.title}</h2>
            <p style={{ color: 'var(--color-text-muted)', fontSize: '0.94rem' }}>
              {selectedCourse.description}
            </p>
            <div style={{ fontSize: '0.88rem', color: 'var(--color-text)' }}>
              <strong>Instructor:</strong> {selectedCourse.instructor} &bull;{' '}
              <strong>Duration:</strong> {selectedCourse.duration}
            </div>
            <p style={{ fontSize: '0.84rem', color: 'var(--color-text-muted)' }}>
              Full course enrollment will be enabled when the Courses module is launched.
            </p>
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => setSelectedCourse(null)}
            >
              Close Preview
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
