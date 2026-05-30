'use client';
import { useState, useEffect, useRef } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';

interface Source {
  index: number;
  source: string;
  department: string;
  page: string | number;
  relevance_score: number;
  snippet: string;
}

interface Message {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  sources?: Source[];
  confidence?: number;
  time?: string;
  accessDenied?: boolean;
  deniedDepts?: string[];
}

interface UserInfo {
  id: number;
  username: string;
  full_name: string;
  department: string;
  role: string;
}

const ROLE_COLORS: Record<string, string> = {
  admin: 'badge-danger',
  hr: 'badge-success',
  finance: 'badge-warning',
  engineering: 'badge-info',
  compliance: 'badge-primary',
};

const EXAMPLE_QUERIES: Record<string, string[]> = {
  admin: ['Show all system stats', 'List all deployment failures', 'Summarize the compliance audit findings'],
  hr: ['What is the PTO policy?', 'Show employee records', 'What are the parental leave benefits?'],
  finance: ['Summarize Q2 finance report', 'Show overdue invoices', 'What is the total revenue?'],
  engineering: ['Show deployment failures from last week', 'List unresolved production alerts', 'What is the deployment process?'],
  compliance: ['Show compliance audit findings', 'List access violations', 'What are the critical findings?'],
};

export default function ChatPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserInfo | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [showSources, setShowSources] = useState<string | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const token = localStorage.getItem('rag_token');
    const userData = localStorage.getItem('rag_user');
    if (!token || !userData) {
      router.push('/login');
      return;
    }
    setUser(JSON.parse(userData));
  }, [router]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (queryText?: string) => {
    const query = queryText || input.trim();
    if (!query || loading) return;
    setInput('');
    const userMsg: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: query,
      time: new Date().toLocaleTimeString(),
    };
    setMessages(prev => [...prev, userMsg]);
    setLoading(true);
    try {
      const data = await api.sendQuery(query);
      const aiMsg: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: data.response,
        sources: data.sources,
        confidence: data.confidence_score,
        time: new Date().toLocaleTimeString(),
        accessDenied: data.access_denied,
        deniedDepts: data.denied_departments,
      };
      setMessages(prev => [...prev, aiMsg]);
    } catch (err: unknown) {
      const errMsg: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: `Error: ${err instanceof Error ? err.message : 'Failed to process query'}`,
        time: new Date().toLocaleTimeString(),
      };
      setMessages(prev => [...prev, errMsg]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('rag_token');
    localStorage.removeItem('rag_user');
    router.push('/login');
  };

  const getConfidenceColor = (score: number) => {
    if (score >= 0.7) return 'bg-success';
    if (score >= 0.4) return 'bg-warning';
    return 'bg-danger';
  };

  const getConfidenceLabel = (score: number) => {
    if (score >= 0.7) return 'High';
    if (score >= 0.4) return 'Medium';
    return 'Low';
  };

  if (!user) return null;

  const examples = EXAMPLE_QUERIES[user.role] || EXAMPLE_QUERIES['admin'];

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className={`${sidebarOpen ? 'w-72' : 'w-0'} transition-all duration-300 bg-surface-2 border-r border-border flex flex-col overflow-hidden`}>
        <div className="p-5 border-b border-border">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-accent flex items-center justify-center text-white font-bold text-sm">
              {user.full_name?.charAt(0) || 'U'}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-semibold text-text truncate">{user.full_name}</div>
              <div className="text-xs text-text-muted">{user.department}</div>
            </div>
          </div>
          <div className="mt-3">
            <span className={`badge ${ROLE_COLORS[user.role] || 'badge-primary'}`}>{user.role.toUpperCase()}</span>
          </div>
        </div>
        <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
          <button onClick={() => router.push('/chat')} className="w-full flex items-center gap-3 px-4 py-3 rounded-xl bg-primary/10 text-primary-light text-sm font-medium">
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M8.625 12a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H8.25m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H12m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 01-2.555-.337A5.972 5.972 0 015.41 20.97a5.969 5.969 0 01-.474-.065 4.48 4.48 0 00.978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25z" /></svg>
            Chat
          </button>
          {user.role === 'admin' && (
            <button onClick={() => router.push('/admin')} className="w-full flex items-center gap-3 px-4 py-3 rounded-xl hover:bg-surface-3/50 text-text-secondary hover:text-text text-sm font-medium transition-colors">
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M10.5 6h9.75M10.5 6a1.5 1.5 0 11-3 0m3 0a1.5 1.5 0 10-3 0M3.75 6H7.5m3 12h9.75m-9.75 0a1.5 1.5 0 01-3 0m3 0a1.5 1.5 0 00-3 0m-3.75 0H7.5m9-6h3.75m-3.75 0a1.5 1.5 0 01-3 0m3 0a1.5 1.5 0 00-3 0m-9.75 0h9.75" /></svg>
              Admin Dashboard
            </button>
          )}
        </nav>
        <div className="p-4 border-t border-border space-y-2">
          <button onClick={handleLogout} className="w-full flex items-center gap-3 px-4 py-3 rounded-xl hover:bg-danger/10 text-text-muted hover:text-danger text-sm font-medium transition-colors">
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6a2.25 2.25 0 00-2.25 2.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15m3 0l3-3m0 0l-3-3m3 3H9" /></svg>
            Sign Out
          </button>
        </div>
      </aside>
      {/* Main Chat */}
      <main className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="h-16 border-b border-border flex items-center px-6 gap-4 bg-surface-2/50 backdrop-blur-sm">
          <button onClick={() => setSidebarOpen(!sidebarOpen)} className="p-2 rounded-lg hover:bg-surface-3 transition-colors">
            <svg className="w-5 h-5 text-text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5" /></svg>
          </button>
          <div className="flex-1">
            <h1 className="text-lg font-semibold gradient-text">Enterprise RAG Assistant</h1>
          </div>
          <div className="flex items-center gap-2 text-xs text-text-muted">
            <div className="w-2 h-2 rounded-full bg-success animate-pulse"></div>
            Connected
          </div>
        </header>
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center animate-fadeIn">
              <div className="w-20 h-20 rounded-3xl bg-gradient-to-br from-primary/20 to-accent/20 flex items-center justify-center mb-6">
                <svg className="w-10 h-10 text-primary-light" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}><path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456zM16.894 20.567L16.5 21.75l-.394-1.183a2.25 2.25 0 00-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 001.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 001.423 1.423l1.183.394-1.183.394a2.25 2.25 0 00-1.423 1.423z" /></svg>
              </div>
              <h2 className="text-2xl font-bold text-text mb-2">Welcome, {user.full_name}</h2>
              <p className="text-text-secondary mb-8 max-w-md">Ask questions about enterprise documents, reports, and data. Your access is limited to <span className="text-primary-light font-semibold">{user.department}</span> department resources.</p>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3 max-w-2xl w-full">
                {examples.map((q, i) => (
                  <button key={i} onClick={() => handleSend(q)} className="glass-card-hover p-4 text-left text-sm text-text-secondary hover:text-text">
                    <span className="text-primary-light text-lg mb-2 block">✦</span>
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}
          {messages.map((msg) => (
            <div key={msg.id} className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'} animate-fadeIn`}>
              <div className={`max-w-[75%] ${msg.type === 'user' ? '' : ''}`}>
                <div className={`rounded-2xl p-4 ${msg.type === 'user' ? 'bg-primary text-white rounded-br-md' : 'glass-card rounded-bl-md'}`}>
                  <div className="text-sm whitespace-pre-wrap leading-relaxed">{msg.content}</div>
                </div>
                {/* Confidence & Sources for AI messages */}
                {msg.type === 'assistant' && msg.confidence !== undefined && (
                  <div className="mt-3 flex flex-wrap items-center gap-3">
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-text-muted">Confidence:</span>
                      <div className="confidence-bar w-20">
                        <div className={`confidence-fill ${getConfidenceColor(msg.confidence)}`} style={{ width: `${msg.confidence * 100}%` }}></div>
                      </div>
                      <span className={`text-xs font-semibold ${msg.confidence >= 0.7 ? 'text-success' : msg.confidence >= 0.4 ? 'text-warning' : 'text-danger'}`}>
                        {getConfidenceLabel(msg.confidence)} ({Math.round(msg.confidence * 100)}%)
                      </span>
                    </div>
                    {msg.sources && msg.sources.length > 0 && (
                      <button
                        onClick={() => setShowSources(showSources === msg.id ? null : msg.id)}
                        className="text-xs text-primary-light hover:text-primary font-medium flex items-center gap-1 transition-colors"
                      >
                        <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" /></svg>
                        {msg.sources.length} Source{msg.sources.length > 1 ? 's' : ''}
                      </button>
                    )}
                    {msg.accessDenied && <span className="badge badge-danger text-xs">Access Denied</span>}
                    {msg.deniedDepts && msg.deniedDepts.length > 0 && (
                      <span className="text-xs text-warning">Restricted: {msg.deniedDepts.join(', ')}</span>
                    )}
                  </div>
                )}
                {/* Source Citations */}
                {showSources === msg.id && msg.sources && (
                  <div className="mt-3 space-y-2 animate-fadeIn">
                    {msg.sources.map((src) => (
                      <div key={src.index} className="glass-card p-3 text-xs">
                        <div className="flex items-center justify-between mb-1.5">
                          <span className="font-semibold text-primary-light">[Source {src.index}] {src.source}</span>
                          <span className="badge badge-primary text-xs">{src.department}</span>
                        </div>
                        <div className="text-text-muted mb-1">Page: {src.page} | Relevance: {Math.round(src.relevance_score * 100)}%</div>
                        <div className="text-text-secondary italic">{src.snippet}</div>
                      </div>
                    ))}
                  </div>
                )}
                <div className="text-xs text-text-muted mt-1 px-1">{msg.time}</div>
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start animate-fadeIn">
              <div className="glass-card rounded-2xl rounded-bl-md p-4">
                <div className="flex items-center gap-2">
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                  <div className="typing-dot"></div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
        {/* Input */}
        <div className="p-4 border-t border-border bg-surface-2/50 backdrop-blur-sm">
          <div className="max-w-4xl mx-auto flex gap-3">
            <input
              ref={inputRef}
              id="chat-input"
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              className="input-field flex-1"
              placeholder="Ask about enterprise documents, reports, or data..."
              disabled={loading}
            />
            <button
              onClick={() => handleSend()}
              disabled={loading || !input.trim()}
              className="btn-primary px-6"
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}><path strokeLinecap="round" strokeLinejoin="round" d="M6 12L3.269 3.126A59.768 59.768 0 0121.485 12 59.77 59.77 0 013.27 20.876L5.999 12zm0 0h7.5" /></svg>
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}
