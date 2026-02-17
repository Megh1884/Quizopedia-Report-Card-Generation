/**
 * Quizopedia - API helpers and auth
 */
const API_BASE = '/api';

function getToken() {
  return localStorage.getItem('quizopedia_access');
}

function getRefreshToken() {
  return localStorage.getItem('quizopedia_refresh');
}

function setTokens(data) {
  if (data.access) localStorage.setItem('quizopedia_access', data.access);
  if (data.refresh) localStorage.setItem('quizopedia_refresh', data.refresh);
  if (data.user) localStorage.setItem('quizopedia_user', JSON.stringify(data.user));
}

function clearAuth() {
  localStorage.removeItem('quizopedia_access');
  localStorage.removeItem('quizopedia_refresh');
  localStorage.removeItem('quizopedia_user');
}

function getUser() {
  try {
    return JSON.parse(localStorage.getItem('quizopedia_user') || 'null');
  } catch {
    return null;
  }
}

function redirectToLogin() {
  clearAuth();
  window.location.href = '/';
}

async function fetchWithAuth(url, options = {}) {
  let token = getToken();
  let resp = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });
  if (resp.status === 401) {
    const refresh = getRefreshToken();
    if (refresh) {
      const refResp = await fetch(`${API_BASE}/auth/token/refresh/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh }),
      });
      if (refResp.ok) {
        const data = await refResp.json();
        setTokens({ access: data.access });
        token = data.access;
        return fetchWithAuth(url, { ...options, _retry: true });
      }
    }
    redirectToLogin();
    throw new Error('Unauthorized');
  }
  return resp;
}

async function apiGet(path) {
  const r = await fetchWithAuth(`${API_BASE}${path}`);
  if (r.status === 204) return null;
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.detail || data.message || 'Request failed');
  return data;
}

async function apiPost(path, body) {
  const r = await fetchWithAuth(`${API_BASE}${path}`, {
    method: 'POST',
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.detail || data.message || 'Request failed');
  return data;
}

async function apiPut(path, body) {
  const r = await fetchWithAuth(`${API_BASE}${path}`, {
    method: 'PUT',
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.detail || data.message || 'Request failed');
  return data;
}

async function apiDelete(path) {
  const r = await fetchWithAuth(`${API_BASE}${path}`, { method: 'DELETE' });
  if (r.status === 204) return null;
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.detail || data.message || 'Request failed');
  return data;
}
