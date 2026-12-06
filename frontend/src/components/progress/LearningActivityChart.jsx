import React, { useState } from 'react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { BarChart3 } from 'lucide-react';

export default function LearningActivityChart({ analytics }) {
  const [granularity, setGranularity] = useState('daily');
  const [metric, setMetric] = useState('hours');

  const dataMap = {
    daily: analytics?.daily_activity || [],
    weekly: analytics?.weekly_activity || [],
    monthly: analytics?.monthly_activity || [],
  };
  const series = dataMap[granularity] || [];

  return (
    <div className="rounded-2xl bg-white p-6 shadow-sm">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-lg font-bold text-[#173F3A]">Learning Activity</h2>
          <p className="text-xs text-[#242B28]/65">
            Based strictly on verified platform activity records.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex rounded-xl bg-[#F5F0E8] p-1">
            {['daily', 'weekly', 'monthly'].map((g) => (
              <button
                key={g}
                type="button"
                onClick={() => setGranularity(g)}
                className={`rounded-lg px-3 py-1 text-xs font-semibold capitalize transition ${
                  granularity === g
                    ? 'bg-[#173F3A] text-white'
                    : 'text-[#242B28]/75 hover:text-[#173F3A]'
                }`}
              >
                {g}
              </button>
            ))}
          </div>

          <div className="flex rounded-xl bg-[#F5F0E8] p-1">
            {[
              { id: 'hours', label: 'Hours' },
              { id: 'activities', label: 'Events' },
            ].map((m) => (
              <button
                key={m.id}
                type="button"
                onClick={() => setMetric(m.id)}
                className={`rounded-lg px-3 py-1 text-xs font-semibold transition ${
                  metric === m.id
                    ? 'bg-[#E9A58D] text-[#242B28]'
                    : 'text-[#242B28]/75 hover:text-[#173F3A]'
                }`}
              >
                {m.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {series.length === 0 ? (
        <div className="mt-6 flex h-60 flex-col items-center justify-center rounded-xl border border-dashed border-[#242B28]/15 bg-[#F5F0E8]/40 text-center">
          <BarChart3 className="h-9 w-9 text-[#173F3A]/35" />
          <p className="mt-2 text-sm font-medium text-[#173F3A]">
            No recorded learning activity yet
          </p>
          <p className="mt-1 max-w-sm text-xs text-[#242B28]/65">
            Complete lessons, quizzes, roadmap milestones, or exchange sessions to see your real activity timeline.
          </p>
        </div>
      ) : (
        <div className="mt-6 h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            {metric === 'hours' ? (
              <AreaChart data={series}>
                <defs>
                  <linearGradient id="ssaiHoursGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#173F3A" stopOpacity={0.35} />
                    <stop offset="95%" stopColor="#173F3A" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E0D8" />
                <XAxis dataKey="period" tick={{ fontSize: 11, fill: '#242B28' }} />
                <YAxis tick={{ fontSize: 11, fill: '#242B28' }} />
                <Tooltip />
                <Area
                  type="monotone"
                  dataKey="hours"
                  name="Learning Hours"
                  stroke="#173F3A"
                  strokeWidth={2}
                  fill="url(#ssaiHoursGrad)"
                />
              </AreaChart>
            ) : (
              <BarChart data={series}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E0D8" />
                <XAxis dataKey="period" tick={{ fontSize: 11, fill: '#242B28' }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#242B28' }} />
                <Tooltip />
                <Bar
                  dataKey="activities"
                  name="Completed Events"
                  fill="#173F3A"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            )}
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
