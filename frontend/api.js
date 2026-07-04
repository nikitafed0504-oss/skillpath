// SkillPath — API-клиент
const API_BASE = 'http://localhost:8000/api';

function getToken() {
  return localStorage.getItem('access_token');
}

async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
    ...(options.headers || {})
  };
  const res = await fetch(API_BASE + path, { ...options, headers });
  if (res.status === 401) {
    localStorage.clear();
    window.location.href = 'index.html';
    return;
  }
  return res;
}

const api = {
  get:    (path)       => apiFetch(path),
  post:   (path, body) => apiFetch(path, { method: 'POST',   body: JSON.stringify(body) }),
  put:    (path, body) => apiFetch(path, { method: 'PUT',    body: JSON.stringify(body) }),
  delete: (path)       => apiFetch(path, { method: 'DELETE' }),
};

async function requireAuth() {
  const token = getToken();
  if (!token) { window.location.href = 'index.html'; return null; }
  try {
    const res = await api.get('/auth/me');
    if (!res || !res.ok) { localStorage.clear(); window.location.href = 'index.html'; return null; }
    return await res.json();
  } catch {
    window.location.href = 'index.html';
    return null;
  }
}

function logout() {
  localStorage.clear();
  window.location.href = 'index.html';
}

function saveAuth(data) {
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('user_id',   data.user_id);
  localStorage.setItem('user_name', data.first_name + ' ' + data.last_name);
  localStorage.setItem('user_role', data.role);
}
