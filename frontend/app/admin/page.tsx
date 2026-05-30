'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/lib/api';

interface UserInfo { id: number; username: string; email: string; full_name: string; department: string; role: string; is_active: boolean; created_at: string; }
interface DocInfo { id: number; filename: string; original_filename: string; doc_type: string; department: string; access_level: string; description: string; chunk_count: number; status: string; ingested_at: string; }
interface AuditLogEntry { id: number; username: string; action: string; resource: string; resource_type: string; query_text: string; status: string; metadata: Record<string, unknown> | null; created_at: string; }
interface Stats { total_users: number; total_documents: number; total_queries: number; total_audit_logs: number; vector_store: { total_chunks: number }; }

const TABS = ['Overview', 'Documents', 'Users', 'Audit Logs'] as const;
type Tab = typeof TABS[number];

export default function AdminPage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<Tab>('Overview');
  const [users, setUsers] = useState<UserInfo[]>([]);
  const [docs, setDocs] = useState<DocInfo[]>([]);
  const [logs, setLogs] = useState<AuditLogEntry[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);
  const [ingesting, setIngesting] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    const token = localStorage.getItem('rag_token');
    const userData = localStorage.getItem('rag_user');
    if (!token || !userData) { router.push('/login'); return; }
    const user = JSON.parse(userData);
    if (user.role !== 'admin') { router.push('/chat'); return; }
    loadData();
  }, [router]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [s, d, u, l] = await Promise.all([api.getStats(), api.getDocuments(), api.getUsers(), api.getAuditLogs()]);
      setStats(s); setDocs(d); setUsers(u); setLogs(l);
    } catch { setMessage('Failed to load data'); }
    finally { setLoading(false); }
  };

  const handleIngestAll = async () => {
    setIngesting(true);
    setMessage('');
    try {
      const result = await api.ingestAll();
      setMessage(`✅ Ingestion complete: ${result.total_chunks} chunks indexed from ${result.details.length} files`);
      loadData();
    } catch (err: unknown) {
      setMessage(`❌ Ingestion failed: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally { setIngesting(false); }
  };

  const handleRoleChange = async (userId: number, newRole: string) => {
    try {
      await api.updateUserRole(userId, newRole);
      setMessage('✅ Role updated successfully');
      loadData();
    } catch (err: unknown) {
      setMessage(`❌ Failed: ${err instanceof Error ? err.message : 'Error'}`);
    }
  };

  const handleDeleteDoc = async (docId: number) => {
    try {
      await api.deleteDocument(docId);
      setMessage('✅ Document deleted');
      loadData();
    } catch (err: unknown) {
      setMessage(`❌ Failed: ${err instanceof Error ? err.message : 'Error'}`);
    }
  };

  const statCards = [
    { label: 'Total Users', value: stats?.total_users || 0, icon: '👥', color: 'from-blue-500/20 to-blue-600/20' },
    { label: 'Documents', value: stats?.total_documents || 0, icon: '📄', color: 'from-green-500/20 to-green-600/20' },
    { label: 'Total Queries', value: stats?.total_queries || 0, icon: '💬', color: 'from-purple-500/20 to-purple-600/20' },
    { label: 'Vector Chunks', value: stats?.vector_store?.total_chunks || 0, icon: '🔗', color: 'from-orange-500/20 to-orange-600/20' },
  ];

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className="w-72 bg-surface-2 border-r border-border flex flex-col">
        <div className="p-5 border-b border-border">
          <h1 className="text-lg font-bold gradient-text">Admin Dashboard</h1>
          <p className="text-xs text-text-muted mt-1">Enterprise RAG Management</p>
        </div>
        <nav className="flex-1 p-4 space-y-1">
          {TABS.map((tab) => (
            <button key={tab} onClick={() => setActiveTab(tab)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-colors ${activeTab === tab ? 'bg-primary/10 text-primary-light' : 'hover:bg-surface-3/50 text-text-secondary hover:text-text'}`}>
              {tab === 'Overview' && '📊'}
              {tab === 'Documents' && '📁'}
              {tab === 'Users' && '👥'}
              {tab === 'Audit Logs' && '📋'}
              <span className="ml-1">{tab}</span>
            </button>
          ))}
        </nav>
        <div className="p-4 border-t border-border space-y-2">
          <button onClick={() => router.push('/chat')} className="w-full flex items-center gap-3 px-4 py-3 rounded-xl hover:bg-surface-3/50 text-text-secondary hover:text-text text-sm font-medium transition-colors">
            💬 Back to Chat
          </button>
        </div>
      </aside>
      {/* Main Content */}
      <main className="flex-1 overflow-y-auto p-8">
        {message && (
          <div className={`mb-6 p-4 rounded-xl text-sm animate-fadeIn ${message.startsWith('✅') ? 'bg-success/10 border border-success/30 text-success' : 'bg-danger/10 border border-danger/30 text-danger'}`}>
            {message}
            <button onClick={() => setMessage('')} className="float-right text-text-muted hover:text-text">✕</button>
          </div>
        )}
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="flex items-center gap-3"><div className="typing-dot"></div><div className="typing-dot"></div><div className="typing-dot"></div></div>
          </div>
        ) : (
          <>
            {/* Overview Tab */}
            {activeTab === 'Overview' && (
              <div className="space-y-8 animate-fadeIn">
                <div>
                  <h2 className="text-2xl font-bold text-text mb-6">System Overview</h2>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                    {statCards.map((s) => (
                      <div key={s.label} className={`glass-card-hover p-6 bg-gradient-to-br ${s.color}`}>
                        <div className="text-3xl mb-2">{s.icon}</div>
                        <div className="text-3xl font-bold text-text">{s.value}</div>
                        <div className="text-sm text-text-secondary mt-1">{s.label}</div>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="glass-card p-6">
                  <h3 className="text-lg font-semibold text-text mb-4">Data Ingestion</h3>
                  <p className="text-sm text-text-secondary mb-4">Ingest all synthetic datasets from the datasets directory into the vector store.</p>
                  <button onClick={handleIngestAll} disabled={ingesting} className="btn-primary">
                    {ingesting ? (
                      <span className="flex items-center gap-2">
                        <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"/><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/></svg>
                        Ingesting...
                      </span>
                    ) : '🚀 Ingest All Datasets'}
                  </button>
                </div>
              </div>
            )}
            {/* Documents Tab */}
            {activeTab === 'Documents' && (
              <div className="animate-fadeIn">
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-2xl font-bold text-text">Documents</h2>
                  <span className="badge badge-primary">{docs.length} total</span>
                </div>
                <div className="glass-card overflow-hidden">
                  <table className="w-full text-sm">
                    <thead><tr className="border-b border-border">
                      <th className="text-left p-4 text-text-muted font-medium">File</th>
                      <th className="text-left p-4 text-text-muted font-medium">Type</th>
                      <th className="text-left p-4 text-text-muted font-medium">Department</th>
                      <th className="text-left p-4 text-text-muted font-medium">Access</th>
                      <th className="text-left p-4 text-text-muted font-medium">Chunks</th>
                      <th className="text-left p-4 text-text-muted font-medium">Status</th>
                      <th className="text-left p-4 text-text-muted font-medium">Actions</th>
                    </tr></thead>
                    <tbody>
                      {docs.map((d) => (
                        <tr key={d.id} className="border-b border-border/50 hover:bg-surface-3/30 transition-colors">
                          <td className="p-4 font-medium text-text">{d.original_filename}</td>
                          <td className="p-4"><span className="badge badge-info">{d.doc_type}</span></td>
                          <td className="p-4 text-text-secondary">{d.department}</td>
                          <td className="p-4"><span className={`badge ${d.access_level === 'public' ? 'badge-success' : d.access_level === 'restricted' ? 'badge-danger' : 'badge-warning'}`}>{d.access_level}</span></td>
                          <td className="p-4 text-text-secondary">{d.chunk_count}</td>
                          <td className="p-4"><span className={`badge ${d.status === 'indexed' ? 'badge-success' : d.status === 'failed' ? 'badge-danger' : 'badge-warning'}`}>{d.status}</span></td>
                          <td className="p-4"><button onClick={() => handleDeleteDoc(d.id)} className="text-danger hover:text-red-400 text-xs font-medium">Delete</button></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
            {/* Users Tab */}
            {activeTab === 'Users' && (
              <div className="animate-fadeIn">
                <h2 className="text-2xl font-bold text-text mb-6">User Management</h2>
                <div className="glass-card overflow-hidden">
                  <table className="w-full text-sm">
                    <thead><tr className="border-b border-border">
                      <th className="text-left p-4 text-text-muted font-medium">User</th>
                      <th className="text-left p-4 text-text-muted font-medium">Email</th>
                      <th className="text-left p-4 text-text-muted font-medium">Department</th>
                      <th className="text-left p-4 text-text-muted font-medium">Role</th>
                      <th className="text-left p-4 text-text-muted font-medium">Change Role</th>
                    </tr></thead>
                    <tbody>
                      {users.map((u) => (
                        <tr key={u.id} className="border-b border-border/50 hover:bg-surface-3/30 transition-colors">
                          <td className="p-4">
                            <div className="font-medium text-text">{u.full_name}</div>
                            <div className="text-xs text-text-muted">@{u.username}</div>
                          </td>
                          <td className="p-4 text-text-secondary">{u.email}</td>
                          <td className="p-4 text-text-secondary">{u.department}</td>
                          <td className="p-4"><span className={`badge ${u.role === 'admin' ? 'badge-danger' : u.role === 'engineering' ? 'badge-info' : u.role === 'hr' ? 'badge-success' : u.role === 'finance' ? 'badge-warning' : 'badge-primary'}`}>{u.role}</span></td>
                          <td className="p-4">
                            <select
                              value={u.role}
                              onChange={(e) => handleRoleChange(u.id, e.target.value)}
                              className="input-field py-1.5 px-3 text-xs w-32"
                            >
                              {['admin', 'hr', 'finance', 'engineering', 'compliance', 'viewer'].map(r => (
                                <option key={r} value={r}>{r}</option>
                              ))}
                            </select>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
            {/* Audit Logs Tab */}
            {activeTab === 'Audit Logs' && (
              <div className="animate-fadeIn">
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-2xl font-bold text-text">Audit Logs</h2>
                  <span className="badge badge-primary">{logs.length} entries</span>
                </div>
                <div className="glass-card overflow-hidden">
                  <table className="w-full text-sm">
                    <thead><tr className="border-b border-border">
                      <th className="text-left p-4 text-text-muted font-medium">Time</th>
                      <th className="text-left p-4 text-text-muted font-medium">User</th>
                      <th className="text-left p-4 text-text-muted font-medium">Action</th>
                      <th className="text-left p-4 text-text-muted font-medium">Resource</th>
                      <th className="text-left p-4 text-text-muted font-medium">Status</th>
                    </tr></thead>
                    <tbody>
                      {logs.map((l) => (
                        <tr key={l.id} className="border-b border-border/50 hover:bg-surface-3/30 transition-colors">
                          <td className="p-4 text-text-muted text-xs">{l.created_at ? new Date(l.created_at).toLocaleString() : '-'}</td>
                          <td className="p-4 text-text">{l.username || '-'}</td>
                          <td className="p-4"><span className="badge badge-info">{l.action}</span></td>
                          <td className="p-4 text-text-secondary text-xs max-w-[200px] truncate">{l.resource || l.query_text || '-'}</td>
                          <td className="p-4"><span className={`badge ${l.status === 'allowed' ? 'badge-success' : 'badge-danger'}`}>{l.status}</span></td>
                        </tr>
                      ))}
                      {logs.length === 0 && (
                        <tr><td colSpan={5} className="p-8 text-center text-text-muted">No audit logs yet. Start using the chat to generate logs.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
