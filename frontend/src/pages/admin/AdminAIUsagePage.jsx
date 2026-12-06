import React, { useEffect, useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import { Bot, AlertCircle } from 'lucide-react';
import { fetchAdminAIUsage, updateAdminAILimit } from '../../services/adminService';

export default function AdminAIUsagePage() {
  const { permissions = [] } = useOutletContext() || {};
  const canConfigure = permissions.includes('ai_usage.configure');

  const [data, setData] = useState(null);
  const [limitInput, setLimitInput] = useState(50);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await fetchAdminAIUsage();
      setData(res);
      setLimitInput(res?.daily_message_limit ?? 50);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load AI usage metrics.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleSaveLimit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    try {
      const updated = await updateAdminAILimit(Number(limitInput));
      setData(updated);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to update AI limit.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-[#173F3A]">AI Usage & Configuration</h1>
        <p className="text-sm text-[#242B28]/70">
          Monitor provider status and usage trends. API keys are never exposed.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <p className="text-sm text-[#242B28]/65">Loading AI metrics...</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-2xl bg-white p-5 shadow-sm">
            <p className="text-xs text-[#242B28]/65">Provider & Model</p>
            <p className="mt-1 text-base font-bold text-[#173F3A]">
              {data?.provider} / {data?.model}
            </p>
            <p className="mt-1 text-xs text-[#242B28]/65">
              Status: {data?.is_configured ? 'Configured' : 'Not Configured'}
            </p>
          </div>
          <div className="rounded-2xl bg-white p-5 shadow-sm">
            <p className="text-xs text-[#242B28]/65">Total AI Requests</p>
            <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.total_requests ?? 0}</p>
          </div>
          <div className="rounded-2xl bg-white p-5 shadow-sm">
            <p className="text-xs text-[#242B28]/65">Failed Requests</p>
            <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.failed_requests ?? 0}</p>
          </div>
          <div className="rounded-2xl bg-white p-5 shadow-sm">
            <p className="text-xs text-[#242B28]/65">Daily User Limit</p>
            <p className="mt-1 text-2xl font-bold text-[#173F3A]">{data?.daily_message_limit ?? 50}</p>
          </div>
        </div>
      )}

      {canConfigure && !loading && (
        <form onSubmit={handleSaveLimit} className="max-w-md rounded-2xl bg-white p-6 shadow-sm space-y-3">
          <div className="flex items-center gap-2 text-sm font-bold text-[#173F3A]">
            <Bot className="h-4 w-4" />
            Adjust Daily AI Message Limit (Super Admin)
          </div>
          <div className="flex gap-2">
            <input
              type="number"
              min={1}
              max={500}
              value={limitInput}
              onChange={(e) => setLimitInput(e.target.value)}
              className="flex-1 rounded-xl border border-[#242B28]/15 px-3 py-2 text-sm"
            />
            <button
              type="submit"
              disabled={saving}
              className="rounded-xl bg-[#173F3A] px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
            >
              {saving ? 'Saving...' : 'Save'}
            </button>
          </div>
        </form>
      )}
    </div>
  );
}
