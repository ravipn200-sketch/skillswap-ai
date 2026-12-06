import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertCircle } from 'lucide-react';
import { fetchAdminAnalytics } from '../../services/adminService';

export default function AdminAnalyticsPage() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        const res = await fetchAdminAnalytics();
        setAnalytics(res);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Failed to load platform analytics.');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#173F3A]">Platform Analytics</h1>
        <p className="text-sm text-[#242B28]/70">
          Metrics calculated exclusively from persisted database records.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading analytics...</p>
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Course Completion Rate</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">
                {analytics?.course_engagement?.completion_rate ?? 0}%
              </p>
            </div>
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Community Posts</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">
                {analytics?.community_engagement?.total_posts ?? 0}
              </p>
            </div>
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Active Mentorships</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">
                {analytics?.mentorship_activity?.active_relationships ?? 0}
              </p>
            </div>
            <div className="rounded-2xl bg-white p-5 shadow-sm">
              <p className="text-xs text-[#242B28]/65">Completed Exchanges</p>
              <p className="mt-1 text-2xl font-bold text-[#173F3A]">
                {analytics?.skill_exchange_participation?.completed_sessions ?? 0}
              </p>
            </div>
          </div>

          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <h2 className="text-base font-bold text-[#173F3A]">Popular Skill Categories</h2>
            {!(analytics?.popular_skill_categories?.length) ? (
              <p className="mt-4 text-sm text-[#242B28]/60">No approved skills categorized yet.</p>
            ) : (
              <div className="mt-4 h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.popular_skill_categories}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E5E0D8" />
                    <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#173F3A" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
