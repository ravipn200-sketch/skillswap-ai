import React, { useEffect, useState } from 'react';
import { Award, AlertCircle } from 'lucide-react';
import { fetchMyAchievements } from '../services/achievementService';
import AchievementCard from '../components/achievements/AchievementCard';

const CATEGORIES = ['All', 'Learning', 'Assessment', 'Community', 'Skill Exchange', 'Consistency'];

export default function AchievementsPage() {
  const [data, setData] = useState({ total_count: 0, earned_count: 0, items: [] });
  const [category, setCategory] = useState('All');
  const [statusFilter, setStatusFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      setError('');
      try {
        const res = await fetchMyAchievements();
        if (res) setData(res);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Failed to load achievements.');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const filtered = (data.items || []).filter((item) => {
    const catOk = category === 'All' || item.category === category;
    const statusOk =
      statusFilter === 'all' ||
      (statusFilter === 'earned' && item.is_earned) ||
      (statusFilter === 'locked' && !item.is_earned);
    return catOk && statusOk;
  });

  return (
    <div className="min-h-screen bg-[#F5F0E8] px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-6xl space-y-6">
        <div className="flex flex-col gap-4 rounded-2xl bg-white p-6 shadow-sm sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-[#173F3A]">
              Achievements & Badges
            </h1>
            <p className="mt-1 text-sm text-[#242B28]/70">
              Earned automatically from verified courses, assessments, roadmaps, exchanges, and community contributions.
            </p>
          </div>
          <div className="flex items-center gap-2 rounded-xl bg-[#D9E8C5] px-4 py-2 text-sm font-bold text-[#173F3A]">
            <Award className="h-5 w-5" />
            <span>
              {data.earned_count} / {data.total_count} Earned
            </span>
          </div>
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-wrap gap-2">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategory(cat)}
                className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
                  category === cat
                    ? 'bg-[#173F3A] text-white'
                    : 'bg-white text-[#242B28] hover:bg-[#D9E8C5]/50'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>

          <div className="flex gap-2">
            {['all', 'earned', 'locked'].map((st) => (
              <button
                key={st}
                type="button"
                onClick={() => setStatusFilter(st)}
                className={`rounded-xl px-3 py-1.5 text-xs font-semibold capitalize transition ${
                  statusFilter === st
                    ? 'bg-[#E9A58D] text-[#242B28]'
                    : 'bg-white text-[#242B28]/70'
                }`}
              >
                {st}
              </button>
            ))}
          </div>
        </div>

        {loading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3, 4, 5, 6].map((i) => (
              <div key={i} className="h-44 animate-pulse rounded-2xl bg-white/70" />
            ))}
          </div>
        ) : filtered.length === 0 ? (
          <div className="rounded-2xl bg-white p-12 text-center shadow-sm">
            <p className="text-sm font-medium text-[#173F3A]">
              No achievements match this filter.
            </p>
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {filtered.map((ach) => (
              <AchievementCard key={ach.achievement_key} achievement={ach} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
