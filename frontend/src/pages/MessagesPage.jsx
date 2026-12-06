import React, { useCallback, useContext, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  MessageSquare,
  Send,
  ShieldBan,
  Flag,
  UserCheck,
  AlertCircle,
} from 'lucide-react';
import {
  fetchConversations,
  fetchConversationMessages,
  sendPrivateMessage,
  blockUser,
} from '../services/messagingService';
import ReportContentModal from '../components/common/ReportContentModal';
import { AuthContext } from '../context/AuthContext';

export default function MessagesPage() {
  const { conversationId } = useParams();
  const navigate = useNavigate();
  const { user } = useContext(AuthContext) || {};
  const currentUserId = user?.id || user?._id;

  const [conversations, setConversations] = useState([]);
  const [activeConversation, setActiveConversation] = useState(null);
  const [messages, setMessages] = useState([]);
  const [messageText, setMessageText] = useState('');
  const [loadingList, setLoadingList] = useState(true);
  const [loadingThread, setLoadingThread] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [reportTarget, setReportTarget] = useState(null);

  const loadConversations = useCallback(async () => {
    try {
      const data = await fetchConversations();
      setConversations(Array.isArray(data) ? data : data?.items || []);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load conversations.');
    } finally {
      setLoadingList(false);
    }
  }, []);

  const loadThread = useCallback(async (id) => {
    if (!id) return;
    setLoadingThread(true);
    try {
      const data = await fetchConversationMessages(id);
      setActiveConversation(data?.conversation || null);
      setMessages(Array.isArray(data?.messages) ? data.messages : []);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Unable to load conversation messages.');
    } finally {
      setLoadingThread(false);
    }
  }, []);

  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  useEffect(() => {
    if (!conversationId) {
      setActiveConversation(null);
      setMessages([]);
      return;
    }
    loadThread(conversationId);
    const interval = setInterval(() => {
      loadThread(conversationId);
    }, 6000);
    return () => clearInterval(interval);
  }, [conversationId, loadThread]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!conversationId || !messageText.trim()) return;
    setSending(true);
    setError('');
    try {
      await sendPrivateMessage(conversationId, messageText.trim());
      setMessageText('');
      await loadThread(conversationId);
      await loadConversations();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to send message.');
    } finally {
      setSending(false);
    }
  };

  const getOtherParticipant = (conv) => {
    if (!conv) return null;
    if (conv.other_user) return conv.other_user;
    const ids = conv.participant_ids || [];
    const otherId = ids.find((pid) => pid !== currentUserId) || ids[0];
    return { id: otherId, full_name: conv.other_user_name || otherId || 'Connection' };
  };

  const handleBlock = async (targetUserId) => {
    if (!targetUserId) return;
    setError('');
    try {
      await blockUser(targetUserId);
      await loadConversations();
      if (conversationId) {
        navigate('/dashboard/messages');
      }
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to block user.');
    }
  };

  const otherPeer = getOtherParticipant(activeConversation);

  return (
    <div className="min-h-screen bg-[#F5F0E8] px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-6xl space-y-4">
        <div className="rounded-2xl bg-white p-6 shadow-sm">
          <h1 className="text-2xl font-bold text-[#173F3A]">Private Messages</h1>
          <p className="mt-1 text-sm text-[#242B28]/70">
            Communicate securely with your accepted mentors, mentees, and skill-exchange partners.
          </p>
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="grid min-h-[540px] overflow-hidden rounded-2xl bg-white shadow-sm md:grid-cols-3">
          {/* Conversations Sidebar */}
          <div className="border-r border-[#F5F0E8] p-4">
            <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-[#242B28]/60">
              Accepted Connections
            </h2>
            {loadingList ? (
              <div className="space-y-2">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="h-16 animate-pulse rounded-xl bg-[#F5F0E8]" />
                ))}
              </div>
            ) : conversations.length === 0 ? (
              <div className="py-12 text-center text-sm text-[#242B28]/65">
                <MessageSquare className="mx-auto mb-2 h-8 w-8 text-[#173F3A]/40" />
                No active conversations yet.
              </div>
            ) : (
              <div className="space-y-2">
                {conversations.map((conv) => {
                  const id = conv.id || conv._id;
                  const peer = getOtherParticipant(conv);
                  const isActive = id === conversationId;
                  return (
                    <button
                      key={id}
                      type="button"
                      onClick={() => navigate(`/dashboard/messages/${id}`)}
                      className={`w-full rounded-xl p-3 text-left transition ${
                        isActive
                          ? 'bg-[#173F3A] text-white'
                          : 'bg-[#F5F0E8]/60 text-[#242B28] hover:bg-[#D9E8C5]/60'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-sm truncate">
                          {peer?.full_name || 'Connected User'}
                        </span>
                        <UserCheck className="h-3.5 w-3.5 shrink-0 opacity-75" />
                      </div>
                      {conv.last_message_preview && (
                        <p
                          className={`mt-1 truncate text-xs ${
                            isActive ? 'text-white/80' : 'text-[#242B28]/70'
                          }`}
                        >
                          {conv.last_message_preview}
                        </p>
                      )}
                    </button>
                  );
                })}
              </div>
            )}
          </div>

          {/* Message Thread */}
          <div className="flex flex-col md:col-span-2">
            {!conversationId ? (
              <div className="flex flex-1 flex-col items-center justify-center p-8 text-center text-[#242B28]/65">
                <MessageSquare className="h-10 w-10 text-[#173F3A]/40" />
                <p className="mt-3 text-sm font-medium">
                  Select a conversation from the left to view messages.
                </p>
              </div>
            ) : (
              <>
                <div className="flex items-center justify-between border-b border-[#F5F0E8] px-6 py-4">
                  <div>
                    <h3 className="font-semibold text-[#173F3A]">
                      {otherPeer?.full_name || 'Conversation'}
                    </h3>
                    <p className="text-xs text-[#242B28]/60">
                      Auto-refreshing every 6s
                    </p>
                  </div>
                  {otherPeer?.id && (
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() =>
                          setReportTarget({
                            target_type: 'user',
                            target_id: otherPeer.id,
                          })
                        }
                        className="inline-flex items-center gap-1 rounded-lg border border-[#242B28]/15 px-2.5 py-1.5 text-xs font-medium text-[#242B28] hover:bg-[#F5F0E8]"
                      >
                        <Flag className="h-3.5 w-3.5" />
                        Report
                      </button>
                      <button
                        type="button"
                        onClick={() => handleBlock(otherPeer.id)}
                        className="inline-flex items-center gap-1 rounded-lg border border-red-200 px-2.5 py-1.5 text-xs font-medium text-red-700 hover:bg-red-50"
                      >
                        <ShieldBan className="h-3.5 w-3.5" />
                        Block
                      </button>
                    </div>
                  )}
                </div>

                <div className="flex-1 space-y-3 overflow-y-auto p-6 max-h-[380px]">
                  {loadingThread && messages.length === 0 ? (
                    <p className="text-sm text-[#242B28]/60">Loading messages...</p>
                  ) : messages.length === 0 ? (
                    <p className="text-sm text-[#242B28]/60">
                      No messages yet. Say hello to start the conversation!
                    </p>
                  ) : (
                    messages.map((msg) => {
                      const msgId = msg.id || msg._id;
                      const isMine = msg.sender_id === currentUserId;
                      return (
                        <motion.div
                          key={msgId}
                          initial={{ opacity: 0, y: 4 }}
                          animate={{ opacity: 1, y: 0 }}
                          className={`flex ${isMine ? 'justify-end' : 'justify-start'}`}
                        >
                          <div
                            className={`max-w-[75%] rounded-2xl px-4 py-2.5 text-sm ${
                              isMine
                                ? 'bg-[#173F3A] text-white'
                                : 'bg-[#F5F0E8] text-[#242B28]'
                            }`}
                          >
                            <p className="whitespace-pre-wrap">{msg.content}</p>
                            {msg.created_at && (
                              <p
                                className={`mt-1 text-[10px] ${
                                  isMine ? 'text-white/70' : 'text-[#242B28]/50'
                                }`}
                              >
                                {new Date(msg.created_at).toLocaleTimeString([], {
                                  hour: '2-digit',
                                  minute: '2-digit',
                                })}
                              </p>
                            )}
                          </div>
                        </motion.div>
                      );
                    })
                  )}
                </div>

                <form
                  onSubmit={handleSend}
                  className="flex items-center gap-3 border-t border-[#F5F0E8] p-4"
                >
                  <input
                    type="text"
                    value={messageText}
                    onChange={(e) => setMessageText(e.target.value)}
                    placeholder="Write a message..."
                    className="flex-1 rounded-xl border border-[#242B28]/15 px-4 py-2.5 text-sm focus:border-[#173F3A] focus:outline-none"
                  />
                  <button
                    type="submit"
                    disabled={sending || !messageText.trim()}
                    className="inline-flex items-center gap-2 rounded-xl bg-[#173F3A] px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-[#173F3A]/90 disabled:opacity-50"
                  >
                    <Send className="h-4 w-4" />
                    Send
                  </button>
                </form>
              </>
            )}
          </div>
        </div>
      </div>

      {reportTarget && (
        <ReportContentModal
          isOpen={Boolean(reportTarget)}
          onClose={() => setReportTarget(null)}
          targetType={reportTarget.target_type}
          targetId={reportTarget.target_id}
        />
      )}
    </div>
  );
}
