const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

function getAuthHeaders() {
  const token = typeof window !== 'undefined' ? localStorage.getItem('rag_token') : null;
  return {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
}

export async function apiRequest(endpoint: string, options: RequestInit = {}) {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: { ...getAuthHeaders(), ...options.headers },
  });
  if (res.status === 401) {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('rag_token');
      localStorage.removeItem('rag_user');
      window.location.href = '/login';
    }
    throw new Error('Unauthorized');
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Request failed' }));
    throw new Error(err.detail || 'Request failed');
  }
  return res.json();
}

export const api = {
  login: (username: string, password: string) =>
    apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    }),
  register: (data: { username: string; email: string; password: string; full_name: string; department: string; role?: string }) =>
    apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  getProfile: () => apiRequest('/auth/me'),
  sendQuery: (query: string, sessionId?: string) =>
    apiRequest('/chat/query', {
      method: 'POST',
      body: JSON.stringify({ query, session_id: sessionId }),
    }),
  getChatHistory: (limit = 50) => apiRequest(`/chat/history?limit=${limit}`),
  getUsers: () => apiRequest('/admin/users'),
  updateUserRole: (userId: number, role: string) =>
    apiRequest(`/admin/users/${userId}/role`, {
      method: 'PUT',
      body: JSON.stringify({ role }),
    }),
  getAuditLogs: (limit = 100) => apiRequest(`/admin/audit-logs?limit=${limit}`),
  getDocuments: () => apiRequest('/admin/documents'),
  getStats: () => apiRequest('/admin/stats'),
  getRoles: () => apiRequest('/admin/roles'),
  ingestAll: () => apiRequest('/documents/ingest-all', { method: 'POST' }),
  deleteDocument: (docId: number) =>
    apiRequest(`/documents/${docId}`, { method: 'DELETE' }),
};
