import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Award,
  BookOpen,
  CheckCircle2,
  Clock,
  GraduationCap,
  Map,
  RefreshCw,
  TrendingUp,
  AlertCircle,
  BarChart2,
} from 'lucide-react';
import {
  fetchCourseProgress,
  fetchLearningAnalytics,
  fetchProgressOverview,
  fetchSkillProgress,
  updateSkillProficiency,
} from '../services/progressService';
import LearningActivityChart from '../components/progress/LearningActivityChart';
import CourseProgressList from '../components/progress/CourseProgressList';
import SkillProgressCard from '../components/progress/SkillProgressCard';

export default function ProgressDashboardPage() {
  const [overview, setOverview] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [courses, setCourses] = useState([]);
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadAll = async () => {
    setLoading(true);
    setError('');
    try {
      const [ov, an, cs, sk] = await Promise.all([
        fetchProgressOverview(),
        fetchLearningAnalytics(),
        fetchCourseProgress(),
        fetchSkillProgress(),
      ]);
      setOverview(ov);
      setAnalytics(an);
      setCourses(cs);
      setSkills(sk);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load learning progress.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleUpdateProficiency = async (payload) => {
    try {
      await updateSkillProficiency(payload);
      const updatedSkills = await fetchSkillProgress();
      setSkills(updatedSkills);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to update proficiency.');
    }
  };

  const statCards = [
    {
      label: 'Courses Enrolled',
      value: overview?.courses_enrolled ?? 0,
      icon: BookOpen,
    },
    {
      label: 'Courses Completed',
      value: overview?.courses_completed ?? 0,
      icon: GraduationCap,
    },
    {
      label: 'Lessons Completed',
      value: overview?.lessons_completed ?? 0,
      icon: CheckCircle2,
    },
    {
      label: 'Learning Hours',
      value: overview?.learning_hours ?? 0,
      icon: Clock,
    },
    {
      label: 'Roadmap Milestones',
      value: overview?.roadmap_milestones_completed ?? 0,
      icon: Map,
    },
    {
      label: 'Exchange Sessions',
      value: overview?.skill_exchange_sessions_completed ?? 0,
      icon: RefreshCw,
    },
    {
      label: 'Achievements Earned',
      value: overview?.achievements_earned ?? 0,
      icon: TrendingUp,
    },
    {
      label: 'Certificates Issued',
      value: overview?.certificates_issued ?? 0,
      icon: Award,
    },
  ];

  return (
    <div className="min-h-screen bg-[#F5F0E8] px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-6xl space-y-6">
        <div className="flex flex-col gap-4 rounded-2xl bg-white p-6 shadow-sm sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-[#173F3A]">
              Unified Learning Progress
            </h1>
            <p className="mt-1 text-sm text-[#242B28]/70">
              Aggregated verified progress across courses, roadmaps, skill exchanges, and assessments.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Link
              to="/dashboard/progress/analytics"
              className="inline-flex items-center gap-2 rounded-xl bg-[#F5F0E8] px-4 py-2 text-xs font-semibold text-[#173F3A] hover:bg-[#D9E8C5]"
            >
              <BarChart2 className="h-4 w-4" />
              Detailed Analytics
            </Link>
            <Link
              to="/dashboard/achievements"
              className="inline-flex items-center gap-2 rounded-xl bg-[#173F3A] px-4 py-2 text-xs font-semibold text-white hover:bg-[#173F3A]/90"
            >
              <Award className="h-4 w-4" />
              Achievements
            </Link>
          </div>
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
              {statCards.map((card, idx) => {
                const Icon = card.icon;
                return (
                  <motion.div
                    key={card.label}
                    initial={{ opacity: 0, y: 6 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: idx * 0.03 }}
                    className="rounded-2xl bg-white p-5 shadow-sm"
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-medium text-[#242B28]/65">
                        {card.label}
                      </span>
                      <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#D9E8C5]/60 text-[#173F3A]">
                        <Icon className="h-4 w-4" />
                      </div>
                    </div>
                    <p className="mt-2 text-2xl font-bold text-[#173F3A]">
                      {card.value}
                    </p>
                  </motion.div>
                );
              })}
            </div>

            <LearningActivityChart analytics={analytics} />

            <CourseProgressList courses={courses} />

            <div className="space-y-4">
              <h2 className="text-lg font-bold text-[#173F3A]">Skill Development</h2>
              {skills.length === 0 ? (
                <div className="rounded-2xl bg-white p-8 text-center shadow-sm">
                  <p className="text-sm font-medium text-[#173F3A]">
                    No learning skills configured yet
                  </p>
                  <p className="mt-1 text-xs text-[#242B28]/65">
                    Add learning goals in your profile or explore skills to track proficiency growth.
                  </p>
                </div>
              ) : (
                <div className="grid gap-4 md:grid-cols-2">
                  {skills.map((skill) => (
                    <SkillProgressCard
                      key={skill.skill_id}
                      skill={skill}
                      onUpdateProficiency={handleUpdateProficiency}
                    />
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
