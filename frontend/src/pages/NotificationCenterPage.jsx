import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Bell,
  Check,
  CheckCheck,
  Trash2,
  AlertCircle,
  ExternalLink,
} from 'lucide-react';
import {
  fetchNotifications,
  markNotificationRead,
  markAllNotificationsRead,
  deleteNotification,
} from '../services/notificationService';

export default function NotificationCenterPage() {
  const navigate = useNavigate();
  const [items, setItems] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [unreadOnly, setUnreadOnly] = useState(false);

  const loadNotifications = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchNotifications({ unread_only: unreadOnly, limit: 50 });
      setItems(Array.isArray(data?.items) ? data.items : []);
      setUnreadCount(data?.unread_count ?? 0);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load notifications.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadNotifications();
  }, [unreadOnly]);

  const handleMarkRead = async (id) => {
    try {
      await markNotificationRead(id);
      await loadNotifications();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Could not mark notification as read.');
    }
  };

  const handleMarkAllRead = async () => {
    try {
      await markAllNotificationsRead();
      await loadNotifications();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Could not mark all notifications as read.');
    }
  };

  const handleDelete = async (id) => {
    try {
      await deleteNotification(id);
      await loadNotifications();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Could not delete notification.');
    }
  };

  return (
    <div className="min-h-screen bg-[#F5F0E8] px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-4xl space-y-6">
        <div className="flex flex-col gap-4 rounded-2xl bg-white p-6 shadow-sm sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-2.5">
              <h1 className="text-2xl font-bold text-[#173F3A]">Notifications</h1>
              {unreadCount > 0 && (
                <span className="rounded-full bg-[#E9A58D] px-2.5 py-0.5 text-xs font-bold text-[#242B28]">
                  {unreadCount} unread
                </span>
              )}
            </div>
            <p className="mt-1 text-sm text-[#242B28]/70">
              Stay updated on mentorship requests, session schedules, replies, and messages.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setUnreadOnly((prev) => !prev)}
              className={`rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                unreadOnly
                  ? 'bg-[#173F3A] text-white'
                  : 'bg-[#F5F0E8] text-[#242B28] hover:bg-[#D9E8C5]'
              }`}
            >
              {unreadOnly ? 'Showing Unread' : 'Filter: Unread Only'}
            </button>
            <button
              type="button"
              onClick={handleMarkAllRead}
              disabled={unreadCount === 0}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#173F3A] px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-[#173F3A]/90 disabled:opacity-40"
            >
              <CheckCheck className="h-4 w-4" />
              Mark All Read
            </button>
          </div>
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {loading ? (
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div
                key={i}
                className="h-24 animate-pulse rounded-2xl bg-white/70 p-6 shadow-sm"
              />
            ))}
          </div>
        ) : items.length === 0 ? (
          <div className="rounded-2xl bg-white p-12 text-center shadow-sm">
            <Bell className="mx-auto h-10 w-10 text-[#173F3A]/40" />
            <h2 className="mt-3 text-lg font-semibold text-[#173F3A]">
              You are all caught up
            </h2>
            <p className="mt-1 text-sm text-[#242B28]/70">
              No notifications match your current filter.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {items.map((notif) => {
              const id = notif.id || notif._id;
              return (
                <motion.div
                  key={id}
                  initial={{ opacity: 0, y: 6 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`flex flex-col gap-3 rounded-2xl p-5 shadow-sm sm:flex-row sm:items-center sm:justify-between ${
                    notif.is_read
                      ? 'bg-white'
                      : 'border-l-4 border-[#173F3A] bg-[#D9E8C5]/30'
                  }`}
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="rounded-full bg-[#F5F0E8] px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wide text-[#173F3A]">
                        {(notif.type || 'system').replace('_', ' ')}
                      </span>
                      {!notif.is_read && (
                        <span className="h-2 w-2 rounded-full bg-[#E9A58D]" />
                      )}
                    </div>
                    <h3 className="text-sm font-semibold text-[#173F3A]">
                      {notif.title}
                    </h3>
                    <p className="text-sm text-[#242B28]/80">{notif.message}</p>
                    {notif.created_at && (
                      <p className="text-xs text-[#242B28]/50">
                        {new Date(notif.created_at).toLocaleString()}
                      </p>
                    )}
                  </div>

                  <div className="flex items-center gap-2 self-end sm:self-center">
                    {notif.link && (
                      <button
                        type="button"
                        onClick={() => navigate(notif.link)}
                        className="inline-flex items-center gap-1 rounded-xl border border-[#242B28]/15 bg-white px-3 py-1.5 text-xs font-medium text-[#173F3A] hover:bg-[#F5F0E8]"
                      >
                        Open
                        <ExternalLink className="h-3 w-3" />
                      </button>
                    )}
                    {!notif.is_read && (
                      <button
                        type="button"
                        onClick={() => handleMarkRead(id)}
                        className="inline-flex items-center gap-1 rounded-xl bg-[#D9E8C5] px-3 py-1.5 text-xs font-semibold text-[#173F3A] hover:bg-[#D9E8C5]/80"
                      >
                        <Check className="h-3.5 w-3.5" />
                        Read
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={() => handleDelete(id)}
                      aria-label="Delete notification"
                      className="rounded-xl p-2 text-[#242B28]/60 hover:bg-red-50 hover:text-red-700"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </motion.div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
