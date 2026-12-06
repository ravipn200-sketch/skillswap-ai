import React from 'react';
import { motion } from 'framer-motion';
import { Award, Lock, CheckCircle2 } from 'lucide-react';

export default function AchievementCard({ achievement }) {
  const earned = Boolean(achievement.is_earned);
  const pct = achievement.threshold
    ? Math.min(100, Math.round((achievement.current_progress / achievement.threshold) * 100))
    : 0;

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      className={`rounded-2xl p-5 shadow-sm transition ${
        earned
          ? 'border border-[#173F3A]/15 bg-white'
          : 'border border-dashed border-[#242B28]/15 bg-white/65 opacity-85'
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div
          className={`flex h-11 w-11 items-center justify-center rounded-xl ${
            earned ? 'bg-[#D9E8C5] text-[#173F3A]' : 'bg-[#F5F0E8] text-[#242B28]/45'
          }`}
        >
          {earned ? <Award className="h-6 w-6" /> : <Lock className="h-5 w-5" />}
        </div>

        <span
          className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
            earned
              ? 'bg-[#D9E8C5] text-[#173F3A]'
              : 'bg-[#F5F0E8] text-[#242B28]/65'
          }`}
        >
          {achievement.category}
        </span>
      </div>

      <h3 className="mt-3 text-base font-bold text-[#173F3A]">{achievement.title}</h3>
      <p className="mt-1 text-xs text-[#242B28]/75">{achievement.description}</p>

      <div className="mt-4">
        <div className="flex items-center justify-between text-[11px] font-medium text-[#242B28]/70">
          <span>
            Progress: {achievement.current_progress} / {achievement.threshold}
          </span>
          <span>{pct}%</span>
        </div>
        <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-[#F5F0E8]">
          <div
            className={`h-full rounded-full ${
              earned ? 'bg-[#173F3A]' : 'bg-[#E9A58D]'
            }`}
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>

      {earned && achievement.awarded_at && (
        <div className="mt-3 flex items-center gap-1.5 text-[11px] font-semibold text-[#173F3A]">
          <CheckCircle2 className="h-3.5 w-3.5" />
          Earned on {new Date(achievement.awarded_at).toLocaleDateString()}
        </div>
      )}
    </motion.div>
  );
}
