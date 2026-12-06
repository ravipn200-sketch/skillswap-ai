import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ArrowLeft, Flame, Target, Award, AlertCircle } from 'lucide-react';
import { fetchLearningAnalytics } from '../services/progressService';

export default function LearningAnalyticsPage() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        const data = await fetchLearningAnalytics();
        setAnalytics(data);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Failed to load learning analytics.');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  return (
    <div className="min-h-screen bg-[#F5F0E8] px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-6xl space-y-6">
        <div className="flex flex-col gap-3 rounded-2xl bg-white p-6 shadow-sm sm:flex-row sm:items-center sm:justify-between">
          <div>
            <Link
              to="/dashboard/progress"
              className="inline-flex items-center gap-1 text-xs font-semibold text-[#173F3A] hover:underline"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Back to Progress
            </Link>
            <h1 className="mt-1 text-2xl font-bold text-[#173F3A]">
              Learning Analytics
            </h1>
            <p className="text-sm text-[#242B28]/70">
              Verified performance across courses, quizzes, assignments, roadmaps, and study consistency.
            </p>
          </div>
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {loading ? (
          <div className="grid gap-4 md:grid-cols-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-36 animate-pulse rounded-2xl bg-white/70" />
            ))}
          </div>
        ) : (
          <>
            <div className="grid gap-4 md:grid-cols-3">
              <div className="rounded-2xl bg-white p-6 shadow-sm">
                <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#242B28]/60">
                  <Flame className="h-4 w-4 text-[#E9A58D]" />
                  Learning Consistency
                </div>
                <p className="mt-3 text-3xl font-bold text-[#173F3A]">
                  {analytics?.learning_consistency?.current_streak_days ?? 0} days
                </p>
                <p className="mt-1 text-xs text-[#242B28]/70">
                  Longest streak: {analytics?.learning_consistency?.longest_streak_days ?? 0} days • Active days: {analytics?.learning_consistency?.active_days_count ?? 0}
                </p>
              </div>

              <div className="rounded-2xl bg-white p-6 shadow-sm">
                <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#242B28]/60">
                  <Target className="h-4 w-4 text-[#173F3A]" />
                  Quiz Performance
                </div>
                <p className="mt-3 text-3xl font-bold text-[#173F3A]">
                  {analytics?.quiz_performance?.average_score ?? 0}%
                </p>
                <p className="mt-1 text-xs text-[#242B28]/70">
                  Attempts: {analytics?.quiz_performance?.attempts_count ?? 0} • Best: {analytics?.quiz_performance?.best_score ?? 0}% • Passed: {analytics?.quiz_performance?.passed_count ?? 0}
                </p>
              </div>

              <div className="rounded-2xl bg-white p-6 shadow-sm">
                <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#242B28]/60">
                  <Award className="h-4 w-4 text-[#173F3A]" />
                  Course & Roadmap Rates
                </div>
                <p className="mt-3 text-3xl font-bold text-[#173F3A]">
                  {analytics?.course_completion_rate ?? 0}%
                </p>
                <p className="mt-1 text-xs text-[#242B28]/70">
                  Course completion • Roadmap milestones: {analytics?.roadmap_progress?.completed_milestones ?? 0}/{analytics?.roadmap_progress?.total_milestones ?? 0} ({analytics?.roadmap_progress?.completion_rate ?? 0}%)
                </p>
              </div>
            </div>

            <div className="rounded-2xl bg-white p-6 shadow-sm">
              <h2 className="text-lg font-bold text-[#173F3A]">
                Skill-Wise Learning Activity
              </h2>
              {!(analytics?.skill_wise_activity?.length) ? (
                <p className="mt-4 text-sm text-[#242B28]/65">
                  No skill-tagged learning activity recorded yet.
                </p>
              ) : (
                <div className="mt-4 h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={analytics.skill_wise_activity}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E0D8" />
                      <XAxis dataKey="skill_name" tick={{ fontSize: 11, fill: '#242B28' }} />
                      <YAxis tick={{ fontSize: 11, fill: '#242B28' }} />
                      <Tooltip />
                      <Bar
                        dataKey="duration_minutes"
                        name="Minutes"
                        fill="#173F3A"
                        radius={[6, 6, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
