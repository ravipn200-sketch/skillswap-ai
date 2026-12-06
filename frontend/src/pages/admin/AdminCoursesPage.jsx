import React, { useEffect, useState } from 'react';
import { CheckCircle2, XCircle, AlertCircle } from 'lucide-react';
import {
  approveAdminCourse,
  fetchAdminCourses,
  rejectAdminCourse,
} from '../../services/adminService';
import AdminConfirmationDialog from '../../components/admin/AdminConfirmationDialog';

export default function AdminCoursesPage() {
  const [courses, setCourses] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [rejectTarget, setRejectTarget] = useState(null);

  const loadCourses = async () => {
    setLoading(true);
    try {
      const data = await fetchAdminCourses({ status: statusFilter || undefined });
      setCourses(data);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load courses.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCourses();
  }, [statusFilter]);

  const handleApprove = async (courseId) => {
    try {
      await approveAdminCourse(courseId);
      await loadCourses();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to approve course.');
    }
  };

  const handleReject = async (reason) => {
    if (!rejectTarget) return;
    try {
      await rejectAdminCourse(rejectTarget.id, reason, 'rejected');
      setRejectTarget(null);
      await loadCourses();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to reject course.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-[#173F3A]">Course Moderation</h1>
          <p className="text-sm text-[#242B28]/70">Review submitted courses before publication.</p>
        </div>
        <div className="flex gap-2">
          {['', 'pending_review', 'published', 'rejected', 'archived'].map((st) => (
            <button
              key={st || 'all'}
              type="button"
              onClick={() => setStatusFilter(st)}
              className={`rounded-full px-3.5 py-1.5 text-xs font-semibold capitalize ${
                statusFilter === st ? 'bg-[#173F3A] text-white' : 'bg-white text-[#242B28]'
              }`}
            >
              {(st || 'All').replace('_', ' ')}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading courses...</p>
      ) : courses.length === 0 ? (
        <div className="rounded-2xl bg-white p-8 text-center text-sm text-[#242B28]/65 shadow-sm">
          No courses match this filter.
        </div>
      ) : (
        <div className="space-y-3">
          {courses.map((c) => (
            <div key={c.id} className="flex flex-col gap-3 rounded-2xl bg-white p-5 shadow-sm sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h3 className="font-bold text-[#173F3A]">{c.title}</h3>
                <p className="text-xs text-[#242B28]/70">
                  Instructor: {c.instructor_name} • {c.category} • {c.sections_count} sections
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className="rounded-full bg-[#F5F0E8] px-3 py-1 text-xs font-semibold capitalize text-[#173F3A]">
                  {c.status.replace('_', ' ')}
                </span>
                {c.status !== 'published' && (
                  <button
                    type="button"
                    onClick={() => handleApprove(c.id)}
                    className="inline-flex items-center gap-1 rounded-xl bg-[#D9E8C5] px-3 py-1.5 text-xs font-semibold text-[#173F3A]"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Publish
                  </button>
                )}
                {c.status !== 'rejected' && (
                  <button
                    type="button"
                    onClick={() => setRejectTarget(c)}
                    className="inline-flex items-center gap-1 rounded-xl border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-700"
                  >
                    <XCircle className="h-3.5 w-3.5" />
                    Reject
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <AdminConfirmationDialog
        isOpen={Boolean(rejectTarget)}
        title="Reject Course"
        description={`Provide feedback for rejecting "${rejectTarget?.title}".`}
        confirmLabel="Reject Course"
        onConfirm={handleReject}
        onClose={() => setRejectTarget(null)}
      />
    </div>
  );
}
