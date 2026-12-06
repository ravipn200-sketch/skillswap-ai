import { Suspense, lazy } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import MainLayout from './layouts/MainLayout';
import DashboardLayout from './layouts/DashboardLayout';
import ProtectedRoute from './components/common/ProtectedRoute';
import { LoadingState } from './components/common/StateFeedback';

// Public & Auth pages
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import ForgotPasswordPage from './pages/ForgotPasswordPage';
import ResetPasswordPage from './pages/ResetPasswordPage';
import NotFoundPage from './pages/NotFoundPage';

// Lazy-loaded feature modules for optimal bundle splitting
const OnboardingPage = lazy(() => import('./pages/OnboardingPage'));
const DashboardPage = lazy(() => import('./pages/DashboardPage'));
const MyLearningPage = lazy(() => import('./pages/MyLearningPage'));
const ExploreSkillsPage = lazy(() => import('./pages/ExploreSkillsPage'));
const SkillDetailsPage = lazy(() => import('./pages/SkillDetailsPage'));
const SavedSkillsPage = lazy(() => import('./pages/SavedSkillsPage'));
const CourseMarketplacePage = lazy(() => import('./pages/CourseMarketplacePage'));
const CourseDetailsPage = lazy(() => import('./pages/CourseDetailsPage'));
const CourseLearningPage = lazy(() => import('./pages/CourseLearningPage'));
const InstructorDashboard = lazy(() => import('./pages/InstructorDashboard'));
const CourseCreationWizard = lazy(() => import('./pages/CourseCreationWizard'));
const SkillExchangePage = lazy(() => import('./pages/SkillExchangePage'));
const MatchDetailPage = lazy(() => import('./pages/MatchDetailPage'));
const ExchangePreferencesPage = lazy(() => import('./pages/ExchangePreferencesPage'));
const AIAssistantPage = lazy(() => import('./pages/AIAssistantPage'));
const RoadmapPage = lazy(() => import('./pages/RoadmapPage'));
const AIQuizGeneratorPage = lazy(() => import('./pages/AIQuizGeneratorPage'));
const CommunityPage = lazy(() => import('./pages/CommunityPage'));
const CommunityCreationPage = lazy(() => import('./pages/CommunityCreationPage'));
const CommunityDetailsPage = lazy(() => import('./pages/CommunityDetailsPage'));
const MentorshipPage = lazy(() => import('./pages/MentorshipPage'));
const MySessionsPage = lazy(() => import('./pages/MySessionsPage'));
const MessagesPage = lazy(() => import('./pages/MessagesPage'));
const NotificationCenterPage = lazy(() => import('./pages/NotificationCenterPage'));
const ProgressDashboardPage = lazy(() => import('./pages/ProgressDashboardPage'));
const LearningAnalyticsPage = lazy(() => import('./pages/LearningAnalyticsPage'));
const AchievementsPage = lazy(() => import('./pages/AchievementsPage'));
const CertificatePage = lazy(() => import('./pages/CertificatePage'));
const CertificateVerificationPage = lazy(() => import('./pages/CertificateVerificationPage'));
const AdminLayout = lazy(() => import('./components/admin/AdminLayout'));
const AdminOverviewPage = lazy(() => import('./pages/admin/AdminOverviewPage'));
const AdminUsersPage = lazy(() => import('./pages/admin/AdminUsersPage'));
const AdminUserDetailsPage = lazy(() => import('./pages/admin/AdminUserDetailsPage'));
const AdminSkillsPage = lazy(() => import('./pages/admin/AdminSkillsPage'));
const AdminCoursesPage = lazy(() => import('./pages/admin/AdminCoursesPage'));
const AdminCommunitiesPage = lazy(() => import('./pages/admin/AdminCommunitiesPage'));
const AdminModerationPage = lazy(() => import('./pages/admin/AdminModerationPage'));
const AdminMentorshipPage = lazy(() => import('./pages/admin/AdminMentorshipPage'));
const AdminExchangesPage = lazy(() => import('./pages/admin/AdminExchangesPage'));
const AdminCertificatesPage = lazy(() => import('./pages/admin/AdminCertificatesPage'));
const AdminAIUsagePage = lazy(() => import('./pages/admin/AdminAIUsagePage'));
const AdminAnalyticsPage = lazy(() => import('./pages/admin/AdminAnalyticsPage'));
const AdminAuditLogsPage = lazy(() => import('./pages/admin/AdminAuditLogsPage'));
const ModulePlaceholderPage = lazy(() => import('./pages/ModulePlaceholderPage'));

function RouteLoader() {
  return (
    <div className="container" style={{ paddingTop: '2rem' }}>
      <LoadingState message="Loading module..." />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Suspense fallback={<RouteLoader />}>
          <Routes>
            <Route element={<MainLayout />}>
              <Route path="/" element={<HomePage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/forgot-password" element={<ForgotPasswordPage />} />
              <Route path="/reset-password" element={<ResetPasswordPage />} />
              <Route path="/verify/:verificationCode" element={<CertificateVerificationPage />} />
              <Route
                path="/onboarding"
                element={
                  <ProtectedRoute>
                    <OnboardingPage />
                  </ProtectedRoute>
                }
              />
              <Route path="*" element={<NotFoundPage />} />
            </Route>

            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<DashboardPage />} />
              <Route path="my-learning" element={<MyLearningPage />} />

              {/* Universal Skill Discovery */}
              <Route path="explore" element={<ExploreSkillsPage />} />
              <Route path="explore/:skillId" element={<SkillDetailsPage />} />
              <Route path="saved-skills" element={<SavedSkillsPage />} />

              {/* Course Marketplace & Learning Player */}
              <Route path="courses" element={<CourseMarketplacePage />} />
              <Route path="courses/:courseId" element={<CourseDetailsPage />} />
              <Route path="learn/:courseId" element={<CourseLearningPage />} />

              {/* Instructor Studio */}
              <Route path="instructor" element={<InstructorDashboard />} />
              <Route path="instructor/courses/create" element={<CourseCreationWizard />} />

              {/* AI Direct & Circular Skill Exchange */}
              <Route path="skill-exchange" element={<SkillExchangePage initialMode="direct" />} />
              <Route path="skill-exchange/direct" element={<SkillExchangePage initialMode="direct" />} />
              <Route path="skill-exchange/circular" element={<SkillExchangePage initialMode="circular" />} />
              <Route path="skill-exchange/matches/:matchId" element={<MatchDetailPage />} />
              <Route path="skill-exchange/groups/:exchangeId" element={<MatchDetailPage />} />
              <Route path="skill-exchange/preferences" element={<ExchangePreferencesPage />} />

              {/* AI Tutor, Personalized Roadmap & AI Quiz Generator */}
              <Route path="ai-assistant" element={<AIAssistantPage />} />
              <Route path="ai-assistant/quiz" element={<AIQuizGeneratorPage />} />
              <Route path="roadmap" element={<RoadmapPage />} />
              <Route path="roadmap/:roadmapId" element={<RoadmapPage />} />
              <Route path="mentorship" element={<MentorshipPage />} />
              <Route path="community" element={<CommunityPage />} />
              <Route path="community/create" element={<CommunityCreationPage />} />
              <Route path="community/:communityId" element={<CommunityDetailsPage />} />
              <Route path="sessions" element={<MySessionsPage />} />
              <Route path="messages" element={<MessagesPage />} />
              <Route path="messages/:conversationId" element={<MessagesPage />} />
              <Route path="notifications" element={<NotificationCenterPage />} />
              <Route path="progress" element={<ProgressDashboardPage />} />
              <Route path="progress/analytics" element={<LearningAnalyticsPage />} />
              <Route path="achievements" element={<AchievementsPage />} />
              <Route path="certificates" element={<CertificatePage />} />
              <Route
                path="settings"
                element={
                  <ModulePlaceholderPage
                    title="Account Settings"
                    description="Manage your profile preferences, notifications, and security settings."
                  />
                }
              />
            </Route>

            {/* Secure Admin Portal */}
            <Route
              path="/admin"
              element={
                <ProtectedRoute>
                  <AdminLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<AdminOverviewPage />} />
              <Route path="users" element={<AdminUsersPage />} />
              <Route path="users/:userId" element={<AdminUserDetailsPage />} />
              <Route path="skills" element={<AdminSkillsPage />} />
              <Route path="courses" element={<AdminCoursesPage />} />
              <Route path="communities" element={<AdminCommunitiesPage />} />
              <Route path="moderation" element={<AdminModerationPage />} />
              <Route path="mentorship" element={<AdminMentorshipPage />} />
              <Route path="exchanges" element={<AdminExchangesPage />} />
              <Route path="certificates" element={<AdminCertificatesPage />} />
              <Route path="ai-usage" element={<AdminAIUsagePage />} />
              <Route path="analytics" element={<AdminAnalyticsPage />} />
              <Route path="audit-logs" element={<AdminAuditLogsPage />} />
            </Route>
          </Routes>
        </Suspense>
      </BrowserRouter>
    </AuthProvider>
  );
}
