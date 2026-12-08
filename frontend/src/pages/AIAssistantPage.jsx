import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import FormattedAIMessage from '../components/ai/FormattedAIMessage';
import {
  AlertTriangle,
  Bot,
  Copy,
  Edit2,
  HelpCircle,
  Map,
  Plus,
  RefreshCw,
  Search,
  Send,
  Trash2,
} from 'lucide-react';
import {
  createConversation,
  deleteConversation,
  fetchAIStatus,
  fetchConversations,
  fetchMessages,
  renameConversation,
  sendTutorMessage,
} from '../services/aiService';
import { LoadingState } from '../components/common/StateFeedback';

const TEACHING_STYLES = [
  { value: 'beginner_friendly', label: 'Beginner-friendly' },
  { value: 'step_by_step', label: 'Step-by-step' },
  { value: 'practical_examples', label: 'Practical examples' },
  { value: 'socratic', label: 'Socratic questioning' },
  { value: 'exam_prep', label: 'Exam preparation' },
  { value: 'quick_revision', label: 'Quick revision' },
];

const LANGUAGES = ['English', 'Kannada', 'Hindi', 'Tamil', 'Telugu', 'Spanish', 'French'];

const SUGGESTED_QUESTIONS = [
  'Explain this concept in simple everyday language',
  'Give me a step-by-step practice exercise',
  'Summarize the key takeaways and common mistakes',
  'Ask me 2 questions to test my understanding',
];

export default function AIAssistantPage() {
  const [aiStatus, setAiStatus] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [activeConvId, setActiveConvId] = useState('');
  const [messages, setMessages] = useState([]);
  const [search, setSearch] = useState('');

  const [input, setInput] = useState('');
  const [teachingStyle, setTeachingStyle] = useState('beginner_friendly');
  const [language, setLanguage] = useState('English');
  const [proficiency, setProficiency] = useState('Beginner');

  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [copiedId, setCopiedId] = useState('');

  const loadInitial = useCallback(async () => {
    setLoading(true);
    try {
      const [statusData, convData] = await Promise.all([
        fetchAIStatus(),
        fetchConversations({ q: search }),
      ]);
      setAiStatus(statusData);
      const list = convData?.items || [];
      setConversations(list);
      if (list.length > 0 && !activeConvId) {
        setActiveConvId(list[0].conversation_id);
      }
    } catch (err) {
      setError(err.message || 'Unable to load AI Tutor.');
    } finally {
      setLoading(false);
    }
  }, [search, activeConvId]);

  useEffect(() => {
    loadInitial();
  }, [loadInitial]);

  useEffect(() => {
    if (!activeConvId) {
      setMessages([]);
      return;
    }
    fetchMessages(activeConvId)
      .then((msgs) => setMessages(msgs || []))
      .catch(() => setMessages([]));
  }, [activeConvId]);

  const handleNewConversation = async () => {
    setError('');
    const created = await createConversation({ title: 'New Learning Session' });
    setConversations((prev) => [created, ...prev]);
    setActiveConvId(created.conversation_id);
    setMessages([]);
  };

  const handleRename = async (conv) => {
    const nextTitle = window.prompt('Rename conversation:', conv.title);
    if (!nextTitle || !nextTitle.trim()) return;
    const updated = await renameConversation(conv.conversation_id, nextTitle.trim());
    setConversations((prev) =>
      prev.map((c) => (c.conversation_id === conv.conversation_id ? updated : c))
    );
  };

  const handleDelete = async (convId) => {
    await deleteConversation(convId);
    setConversations((prev) => prev.filter((c) => c.conversation_id !== convId));
    if (activeConvId === convId) {
      setActiveConvId('');
      setMessages([]);
    }
  };

  const handleSend = async (customPrompt = null, regenerate = false) => {
    const text = (customPrompt !== null ? customPrompt : input).trim();
    if (!text && !regenerate) return;

    setError('');
    setSending(true);
    try {
      let convId = activeConvId;
      if (!convId) {
        const created = await createConversation({
          title: text.slice(0, 42) || 'Learning Session',
        });
        setConversations((prev) => [created, ...prev]);
        convId = created.conversation_id;
        setActiveConvId(convId);
      }

      const res = await sendTutorMessage(convId, {
        content: text || 'Regenerate last response',
        teaching_style: teachingStyle,
        language,
        proficiency,
        regenerate_last: regenerate,
      });

      setMessages((prev) => {
        const next = [...prev];
        if (res.user_message) next.push(res.user_message);
        if (res.assistant_message) next.push(res.assistant_message);
        return next;
      });
      if (!regenerate && customPrompt === null) setInput('');
    } catch (err) {
      setError(err.message || 'Could not generate AI response.');
    } finally {
      setSending(false);
    }
  };

  const handleCopy = async (msg) => {
    try {
      await navigator.clipboard.writeText(msg.content);
      setCopiedId(msg.message_id);
      setTimeout(() => setCopiedId(''), 1500);
    } catch {
      // Ignore clipboard errors
    }
  };

  if (loading) return <LoadingState message="Loading AI Learning Assistant..." />;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div>
          <span className="badge badge-accent">
            <Bot size={13} />
            AI Learning Assistant
          </span>
          <h1 style={{ fontSize: '1.75rem', marginTop: '0.3rem' }}>Personal AI Tutor</h1>
        </div>
        <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
          <Link to="/dashboard/roadmap" className="btn btn-outline">
            <Map size={16} />
            Learning Roadmaps
          </Link>
          <Link to="/dashboard/ai-assistant/quiz" className="btn btn-secondary">
            <HelpCircle size={16} />
            AI Quiz Generator
          </Link>
        </div>
      </div>

      {aiStatus && !aiStatus.configured && (
        <div
          role="status"
          className="card"
          style={{
            backgroundColor: 'var(--color-warning-bg)',
            borderColor: 'rgba(154, 91, 19, 0.3)',
            color: 'var(--color-warning)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.85rem',
            padding: '1rem 1.25rem',
          }}
        >
          <AlertTriangle size={20} style={{ flexShrink: 0 }} />
          <div style={{ fontSize: '0.9rem' }}>
            <strong>AI Provider Setup Required:</strong> {aiStatus.message}
          </div>
        </div>
      )}

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
          gap: '1.25rem',
          alignItems: 'start',
        }}
      >
        {/* Conversations Sidebar */}
        <aside className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem', maxWidth: '340px', width: '100%' }}>
          <button type="button" className="btn btn-primary" onClick={handleNewConversation}>
            <Plus size={16} />
            New Conversation
          </button>

          <div style={{ position: 'relative' }}>
            <Search size={15} style={{ position: 'absolute', left: '0.8rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--color-text-muted)' }} />
            <input
              type="search"
              className="form-input"
              style={{ paddingLeft: '2.2rem', fontSize: '0.86rem' }}
              placeholder="Search conversations..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', maxHeight: '380px', overflowY: 'auto' }}>
            {conversations.map((conv) => {
              const active = conv.conversation_id === activeConvId;
              return (
                <div
                  key={conv.conversation_id}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: '0.4rem',
                    padding: '0.55rem 0.7rem',
                    borderRadius: 'var(--radius-sm)',
                    backgroundColor: active ? 'var(--color-accent)' : 'var(--color-bg-elevated)',
                    border: active ? '1.5px solid var(--color-primary)' : '1px solid var(--color-border)',
                  }}
                >
                  <button
                    type="button"
                    onClick={() => setActiveConvId(conv.conversation_id)}
                    style={{
                      flex: 1,
                      background: 'none',
                      border: 'none',
                      textAlign: 'left',
                      cursor: 'pointer',
                      fontWeight: active ? 700 : 500,
                      fontSize: '0.86rem',
                      color: 'var(--color-primary)',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                    }}
                  >
                    {conv.title}
                  </button>
                  <button type="button" onClick={() => handleRename(conv)} aria-label="Rename" style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--color-text-muted)' }}>
                    <Edit2 size={13} />
                  </button>
                  <button type="button" onClick={() => handleDelete(conv.conversation_id)} aria-label="Delete" style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--color-danger)' }}>
                    <Trash2 size={13} />
                  </button>
                </div>
              );
            })}
          </div>
        </aside>

        {/* Chat Area */}
        <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', flex: 1 }}>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '0.65rem' }}>
            <select className="form-input" value={teachingStyle} onChange={(e) => setTeachingStyle(e.target.value)} aria-label="Teaching style">
              {TEACHING_STYLES.map((s) => (
                <option key={s.value} value={s.value}>{s.label}</option>
              ))}
            </select>
            <select className="form-input" value={proficiency} onChange={(e) => setProficiency(e.target.value)} aria-label="Proficiency level">
              <option value="Beginner">Beginner</option>
              <option value="Intermediate">Intermediate</option>
              <option value="Advanced">Advanced</option>
            </select>
            <select className="form-input" value={language} onChange={(e) => setLanguage(e.target.value)} aria-label="Language">
              {LANGUAGES.map((l) => (
                <option key={l} value={l}>{l}</option>
              ))}
            </select>
          </div>

          {error && (
            <div role="alert" style={{ padding: '0.75rem', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--color-danger-bg)', color: 'var(--color-danger)', fontSize: '0.88rem' }}>
              {error}
            </div>
          )}

          {/* Messages */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', minHeight: '260px', maxHeight: '420px', overflowY: 'auto', padding: '0.5rem 0' }}>
            {messages.length === 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', padding: '1rem', backgroundColor: 'var(--color-bg-elevated)', borderRadius: 'var(--radius-md)' }}>
                <strong style={{ color: 'var(--color-primary)' }}>Suggested prompts</strong>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
                  {SUGGESTED_QUESTIONS.map((q) => (
                    <button
                      key={q}
                      type="button"
                      className="badge badge-accent"
                      style={{ border: 'none', cursor: 'pointer' }}
                      onClick={() => setInput(q)}
                    >
                      {q}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              messages.map((msg) => (
                <div
                  key={msg.message_id}
                  style={{
                    alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                    maxWidth: '85%',
                    padding: '0.85rem 1rem',
                    borderRadius: 'var(--radius-md)',
                    backgroundColor: msg.role === 'user' ? 'var(--color-primary)' : 'var(--color-bg-elevated)',
                    color: msg.role === 'user' ? '#FFFFFF' : 'var(--color-text)',
                    border: msg.role === 'assistant' ? '1px solid var(--color-border)' : 'none',
                  }}
                >
                  {msg.role === 'assistant' ? (
                    <FormattedAIMessage content={msg.content} />
                  ) : (
                    <div style={{ whiteSpace: 'pre-wrap', fontSize: '0.92rem' }}>{msg.content}</div>
                  )}
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.75rem', marginTop: '0.4rem', fontSize: '0.72rem', opacity: 0.75 }}>
                    <span>{new Date(msg.created_at).toLocaleTimeString()}</span>
                    {msg.role === 'assistant' && (
                      <span style={{ display: 'inline-flex', gap: '0.4rem' }}>
                        <button type="button" onClick={() => handleCopy(msg)} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'inherit' }}>
                          <Copy size={12} /> {copiedId === msg.message_id ? 'Copied' : 'Copy'}
                        </button>
                        <button type="button" onClick={() => handleSend('', true)} disabled={sending} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'inherit' }}>
                          <RefreshCw size={12} /> Regenerate
                        </button>
                      </span>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
            style={{ display: 'flex', gap: '0.6rem' }}
          >
            <input
              type="text"
              className="form-input"
              placeholder="Ask anything you want to learn..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
            />
            <button type="submit" className="btn btn-primary" disabled={sending}>
              <Send size={16} />
              {sending ? 'Thinking...' : 'Send'}
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
