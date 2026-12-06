import React, { useEffect, useState } from 'react';
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  Award,
  BookOpen,
  Bot,
  Compass,
  Flag,
  GraduationCap,
  MessageSquare,
  Users,
  AlertCircle,
} from 'lucide-react';
import { fetchAdminAnalytics, fetchAdminOverview } from '../../services/adminService';

export default function AdminOverviewPage() {
  const [overview, setOverview] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      try {
        const [ov, an] = await Promise.all([
          fetchAdminOverview(),
          fetchAdminAnalytics(),
        ]);
        setOverview(ov);
        setAnalytics(an);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Failed to load admin overview.');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const kpis = [
    { label: 'Total Users', value: overview?.total_users ?? 0, icon: Users },
    { label: 'Active Users', value: overview?.active_users ?? 0, icon: Users },
    { label: 'New (7d)', value: overview?.new_registrations_7d ?? 0, icon: Users },
    { label: 'Published Courses', value: overview?.published_courses ?? 0, icon: GraduationCap },
    { label: 'Pending Courses', value: overview?.pending_course_reviews ?? 0, icon: BookOpen },
    { label: 'Total Enrollments', value: overview?.total_enrollments ?? 0, icon: BookOpen },
    { label: 'Approved Skills', value: overview?.approved_skills ?? 0, icon: Compass },
    { label: 'Pending Skills', value: overview?.pending_custom_skills ?? 0, icon: Compass },
    { label: 'Active Communities', value: overview?.active_communities ?? 0, icon: MessageSquare },
    { label: 'Pending Reports', value: overview?.pending_reports ?? 0, icon: Flag },
    { label: 'Certificates Issued', value: overview?.certificates_issued ?? 0, icon: Award },
    { label: 'AI Requests', value: overview?.total_ai_requests ?? 0, icon: Bot },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#173F3A]">Platform Overview</h1>
        <p className="text-sm text-[#242B28]/70">
          Real-time operational metrics from verified platform collections.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {[1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
            <div key={i} className="h-24 animate-pulse rounded-2xl bg-white/70" />
          ))}
        </div>
      ) : (
        <>
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
            {kpis.map((k) => {
              const Icon = k.icon;
              return (
                <div key={k.label} className="rounded-2xl bg-white p-5 shadow-sm">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-medium text-[#242B28]/65">{k.label}</span>
                    <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#D9E8C5]/60 text-[#173F3A]">
                      <Icon className="h-4 w-4" />
                    </div>
                  </div>
                  <p className="mt-2 text-2xl font-bold text-[#173F3A]">{k.value}</p>
                </div>
              );
            })}
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-2xl bg-white p-6 shadow-sm">
              <h2 className="text-base font-bold text-[#173F3A]">User Registration Trends</h2>
              {!(analytics?.registration_trends?.length) ? (
                <p className="mt-6 text-sm text-[#242B28]/60">No registration trend data yet.</p>
              ) : (
                <div className="mt-4 h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={analytics.registration_trends}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E5E0D8" />
                      <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Area type="monotone" dataKey="count" stroke="#173F3A" fill="#D9E8C5" />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            <div className="rounded-2xl bg-white p-6 shadow-sm">
              <h2 className="text-base font-bold text-[#173F3A]">Recent Administrative Activity</h2>
              {!(overview?.recent_activity?.length) ? (
                <p className="mt-6 text-sm text-[#242B28]/60">No administrative actions recorded yet.</p>
              ) : (
                <div className="mt-4 space-y-2.5">
                  {overview.recent_activity.slice(0, 6).map((act) => (
                    <div
                      key={act.audit_id}
                      className="flex items-center justify-between rounded-xl bg-[#F5F0E8]/60 px-4 py-2.5 text-xs"
                    >
                      <div>
                        <span className="font-semibold text-[#173F3A]">{act.action}</span>
                        <span className="ml-2 text-[#242B28]/70">
                          ({act.entity_type}: {act.entity_id})
                        </span>
                      </div>
                      <span className="text-[#242B28]/55">
                        {act.timestamp ? new Date(act.timestamp).toLocaleDateString() : ''}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
