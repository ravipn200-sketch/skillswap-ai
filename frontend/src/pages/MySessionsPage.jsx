import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  Calendar,
  Clock,
  Globe,
  Link as LinkIcon,
  Plus,
  Users,
  Video,
  XCircle,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';
import {
  fetchLearningSessions,
  createLearningSession,
  cancelLearningSession,
} from '../services/mentorshipService';

const STATUS_BADGES = {
  scheduled: 'bg-[#D9E8C5] text-[#173F3A]',
  completed: 'bg-[#F5F0E8] text-[#173F3A]',
  cancelled: 'bg-red-50 text-red-700',
};

const SESSION_TYPES = [
  { value: 'mentorship', label: 'Mentorship Session' },
  { value: 'skill_exchange', label: 'Skill Exchange' },
  { value: 'study_group', label: 'Study Group' },
];

export default function MySessionsPage() {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [cancellingId, setCancellingId] = useState(null);
  const [filter, setFilter] = useState('all');

  const defaultTz =
    typeof Intl !== 'undefined' && Intl.DateTimeFormat
      ? Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'
      : 'UTC';

  const [form, setForm] = useState({
    title: '',
    description: '',
    session_type: 'mentorship',
    participant_ids_raw: '',
    scheduled_start: '',
    scheduled_end: '',
    timezone: defaultTz,
    meeting_url: '',
  });

  const loadSessions = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchLearningSessions();
      setSessions(Array.isArray(data) ? data : data?.items || []);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load learning sessions.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSessions();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    try {
      const participantIds = form.participant_ids_raw
        .split(',')
        .map((id) => id.trim())
        .filter(Boolean);

      const payload = {
        title: form.title.trim(),
        description: form.description.trim() || undefined,
        session_type: form.session_type,
        participant_ids: participantIds,
        scheduled_start: new Date(form.scheduled_start).toISOString(),
        scheduled_end: new Date(form.scheduled_end).toISOString(),
        timezone: form.timezone.trim() || 'UTC',
        meeting_url: form.meeting_url.trim() || undefined,
      };

      await createLearningSession(payload);
      setShowModal(false);
      setForm({
        title: '',
        description: '',
        session_type: 'mentorship',
        participant_ids_raw: '',
        scheduled_start: '',
        scheduled_end: '',
        timezone: defaultTz,
        meeting_url: '',
      });
      await loadSessions();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Could not schedule session.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleCancel = async (sessionId) => {
    setCancellingId(sessionId);
    setError('');
    try {
      await cancelLearningSession(sessionId);
      await loadSessions();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to cancel session.');
    } finally {
      setCancellingId(null);
    }
  };

  const filteredSessions = sessions.filter((s) =>
    filter === 'all' ? true : s.status === filter
  );

  return (
    <div className="min-h-screen bg-[#F5F0E8] px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-6xl space-y-6">
        <div className="flex flex-col gap-4 rounded-2xl bg-white p-6 shadow-sm sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-[#173F3A]">Learning Sessions</h1>
            <p className="mt-1 text-sm text-[#242B28]/70">
              Schedule and manage mentorship calls, skill exchanges, and study sessions.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setShowModal(true)}
            className="inline-flex items-center gap-2 rounded-xl bg-[#173F3A] px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-[#173F3A]/90"
          >
            <Plus className="h-4 w-4" />
            Schedule Session
          </button>
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="flex flex-wrap gap-2">
          {['all', 'scheduled', 'completed', 'cancelled'].map((status) => (
            <button
              key={status}
              type="button"
              onClick={() => setFilter(status)}
              className={`rounded-full px-4 py-1.5 text-sm font-medium capitalize transition ${
                filter === status
                  ? 'bg-[#173F3A] text-white'
                  : 'bg-white text-[#242B28] hover:bg-[#D9E8C5]/50'
              }`}
            >
              {status}
            </button>
          ))}
        </div>

        {loading ? (
          <div className="grid gap-4 md:grid-cols-2">
            {[1, 2, 3, 4].map((i) => (
              <div
                key={i}
                className="h-44 animate-pulse rounded-2xl bg-white/70 p-6 shadow-sm"
              />
            ))}
          </div>
        ) : filteredSessions.length === 0 ? (
          <div className="rounded-2xl bg-white p-12 text-center shadow-sm">
            <Calendar className="mx-auto h-10 w-10 text-[#173F3A]/40" />
            <h2 className="mt-3 text-lg font-semibold text-[#173F3A]">
              No sessions found
            </h2>
            <p className="mt-1 text-sm text-[#242B28]/70">
              Schedule a session with a mentor or exchange partner to get started.
            </p>
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {filteredSessions.map((session) => {
              const sessionId = session.id || session._id;
              const badgeClass =
                STATUS_BADGES[session.status] || 'bg-[#F5F0E8] text-[#242B28]';
              return (
                <motion.div
                  key={sessionId}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="flex flex-col justify-between rounded-2xl bg-white p-6 shadow-sm"
                >
                  <div className="space-y-3">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <span className="inline-block rounded-full bg-[#F5F0E8] px-2.5 py-0.5 text-xs font-medium capitalize text-[#173F3A]">
                          {(session.session_type || 'mentorship').replace('_', ' ')}
                        </span>
                        <h3 className="mt-2 text-lg font-semibold text-[#173F3A]">
                          {session.title}
                        </h3>
                      </div>
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${badgeClass}`}
                      >
                        {session.status}
                      </span>
                    </div>

                    {session.description && (
                      <p className="text-sm text-[#242B28]/80">{session.description}</p>
                    )}

                    <div className="space-y-1.5 text-xs text-[#242B28]/75">
                      <div className="flex items-center gap-2">
                        <Clock className="h-3.5 w-3.5 text-[#173F3A]" />
                        <span>
                          {session.scheduled_start
                            ? new Date(session.scheduled_start).toLocaleString()
                            : 'TBD'}{' '}
                          –{' '}
                          {session.scheduled_end
                            ? new Date(session.scheduled_end).toLocaleTimeString([], {
                                hour: '2-digit',
                                minute: '2-digit',
                              })
                            : 'TBD'}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <Globe className="h-3.5 w-3.5 text-[#173F3A]" />
                        <span>Timezone: {session.timezone || 'UTC'}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <Users className="h-3.5 w-3.5 text-[#173F3A]" />
                        <span>
                          Participants: {(session.participant_ids || []).length}
                        </span>
                      </div>
                      {session.meeting_url && (
                        <div className="flex items-center gap-2">
                          <Video className="h-3.5 w-3.5 text-[#173F3A]" />
                          <a
                            href={session.meeting_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 font-medium text-[#173F3A] underline"
                          >
                            Join Meeting
                            <LinkIcon className="h-3 w-3" />
                          </a>
                        </div>
                      )}
                    </div>
                  </div>

                  {session.status === 'scheduled' && (
                    <div className="mt-5 flex justify-end border-t border-[#F5F0E8] pt-4">
                      <button
                        type="button"
                        disabled={cancellingId === sessionId}
                        onClick={() => handleCancel(sessionId)}
                        className="inline-flex items-center gap-1.5 rounded-xl border border-red-200 px-3 py-1.5 text-xs font-semibold text-red-700 transition hover:bg-red-50 disabled:opacity-50"
                      >
                        <XCircle className="h-3.5 w-3.5" />
                        {cancellingId === sessionId ? 'Cancelling...' : 'Cancel Session'}
                      </button>
                    </div>
                  )}

                  {session.status === 'completed' && (
                    <div className="mt-5 flex items-center gap-1.5 border-t border-[#F5F0E8] pt-4 text-xs font-medium text-[#173F3A]">
                      <CheckCircle2 className="h-4 w-4" />
                      Completed
                    </div>
                  )}
                </motion.div>
              );
            })}
          </div>
        )}
      </div>

      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <motion.div
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl"
          >
            <h2 className="text-xl font-bold text-[#173F3A]">Schedule Learning Session</h2>
            <form onSubmit={handleCreate} className="mt-4 space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#242B28]">
                  Title
                </label>
                <input
                  type="text"
                  required
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                  placeholder="e.g., Weekly Python & Data Structures Review"
                  className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                />
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="block text-xs font-semibold text-[#242B28]">
                    Session Type
                  </label>
                  <select
                    value={form.session_type}
                    onChange={(e) => setForm({ ...form, session_type: e.target.value })}
                    className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                  >
                    {SESSION_TYPES.map((t) => (
                      <option key={t.value} value={t.value}>
                        {t.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#242B28]">
                    Timezone (IANA)
                  </label>
                  <input
                    type="text"
                    required
                    value={form.timezone}
                    onChange={(e) => setForm({ ...form, timezone: e.target.value })}
                    className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#242B28]">
                  Participant User IDs (comma-separated)
                </label>
                <input
                  type="text"
                  required
                  value={form.participant_ids_raw}
                  onChange={(e) =>
                    setForm({ ...form, participant_ids_raw: e.target.value })
                  }
                  placeholder="user_id_1, user_id_2"
                  className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                />
              </div>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="block text-xs font-semibold text-[#242B28]">
                    Start Time
                  </label>
                  <input
                    type="datetime-local"
                    required
                    value={form.scheduled_start}
                    onChange={(e) =>
                      setForm({ ...form, scheduled_start: e.target.value })
                    }
                    className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-[#242B28]">
                    End Time
                  </label>
                  <input
                    type="datetime-local"
                    required
                    value={form.scheduled_end}
                    onChange={(e) => setForm({ ...form, scheduled_end: e.target.value })}
                    className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#242B28]">
                  Meeting URL (optional)
                </label>
                <input
                  type="url"
                  value={form.meeting_url}
                  onChange={(e) => setForm({ ...form, meeting_url: e.target.value })}
                  placeholder="https://meet.example.com/room"
                  className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#242B28]">
                  Description (optional)
                </label>
                <textarea
                  rows={2}
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                  className="mt-1 w-full rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm focus:border-[#173F3A] focus:outline-none"
                />
              </div>

              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="rounded-xl px-4 py-2 text-sm font-medium text-[#242B28] hover:bg-[#F5F0E8]"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="rounded-xl bg-[#173F3A] px-4 py-2 text-sm font-semibold text-white hover:bg-[#173F3A]/90 disabled:opacity-50"
                >
                  {submitting ? 'Scheduling...' : 'Create Session'}
                </button>
              </div>
            </form>
          </motion.div>
        </div>
      )}
    </div>
  );
}
