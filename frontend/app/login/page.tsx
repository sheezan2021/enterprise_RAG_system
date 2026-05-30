'use client';
import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';

const DEMO_USERS = [
  { username: 'admin', role: 'Admin', department: 'Admin', icon: '🛡️' },
  { username: 'sarah.johnson', role: 'HR', department: 'HR', icon: '👥' },
  { username: 'michael.chen', role: 'Engineering', department: 'Engineering', icon: '⚙️' },
  { username: 'emily.rodriguez', role: 'Finance', department: 'Finance', icon: '💰' },
  { username: 'robert.garcia', role: 'Compliance', department: 'Compliance', icon: '📋' },
];

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await api.login(username, password);
      localStorage.setItem('rag_token', data.access_token);
      localStorage.setItem('rag_user', JSON.stringify(data.user));
      router.push('/chat');
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  const quickLogin = async (user: string) => {
    setUsername(user);
    setPassword('password123');
    setError('');
    setLoading(true);
    try {
      const data = await api.login(user, 'password123');
      localStorage.setItem('rag_token', data.access_token);
      localStorage.setItem('rag_user', JSON.stringify(data.user));
      router.push('/chat');
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background effects */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-[-20%] left-[-10%] w-[600px] h-[600px] rounded-full bg-primary/10 blur-[120px]" />
        <div className="absolute bottom-[-20%] right-[-10%] w-[500px] h-[500px] rounded-full bg-accent/10 blur-[120px]" />
      </div>
      <div className="w-full max-w-md relative z-10 animate-fadeIn">
        {/* Logo & Title */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-primary to-accent mb-4">
            <svg className="w-8 h-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0112 15a9.065 9.065 0 00-6.23.693L5 14.5m14.8.8l1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0112 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5" />
            </svg>
          </div>
          <h1 className="text-3xl font-bold gradient-text mb-2">Enterprise RAG</h1>
          <p className="text-text-secondary text-sm">Secure AI-Powered Enterprise Intelligence</p>
        </div>
        {/* Login Form */}
        <div className="glass-card p-8 mb-6">
          <form onSubmit={handleLogin} className="space-y-5">
            <div>
              <label htmlFor="login-username" className="block text-sm font-medium text-text-secondary mb-2">Username</label>
              <input
                id="login-username"
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="input-field"
                placeholder="Enter username"
                required
              />
            </div>
            <div>
              <label htmlFor="login-password" className="block text-sm font-medium text-text-secondary mb-2">Password</label>
              <input
                id="login-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input-field"
                placeholder="Enter password"
                required
              />
            </div>
            {error && (
              <div className="bg-danger/10 border border-danger/30 rounded-xl p-3 text-danger text-sm animate-fadeIn">
                {error}
              </div>
            )}
            <button
              type="submit"
              disabled={loading}
              className="btn-primary w-full"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"/><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/></svg>
                  Signing in...
                </span>
              ) : 'Sign In'}
            </button>
          </form>
        </div>
        {/* Quick Login */}
        <div className="glass-card p-6">
          <p className="text-text-muted text-xs text-center mb-4 uppercase tracking-wider font-semibold">Demo Accounts</p>
          <div className="grid grid-cols-1 gap-2">
            {DEMO_USERS.map((u) => (
              <button
                key={u.username}
                onClick={() => quickLogin(u.username)}
                disabled={loading}
                className="flex items-center gap-3 p-3 rounded-xl bg-surface/50 hover:bg-surface-3/50 border border-transparent hover:border-primary/30 transition-all text-left group"
              >
                <span className="text-xl">{u.icon}</span>
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-medium text-text group-hover:text-primary-light transition-colors">{u.username}</div>
                  <div className="text-xs text-text-muted">{u.department} Department</div>
                </div>
                <span className="badge badge-primary text-xs">{u.role}</span>
              </button>
            ))}
          </div>
          <p className="text-text-muted text-xs text-center mt-4">Password: <code className="text-primary-light">password123</code></p>
        </div>
      </div>
    </div>
  );
}
