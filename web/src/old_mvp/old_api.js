const getToken = () => localStorage.getItem('token') || '';

async function request(path, opts = {}) {
  const token = getToken();
  const headers = {
    ...(opts.headers || {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const res = await fetch(path, { ...opts, headers });
  const text = await res.text();

  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch {}

  if (!res.ok) {
    const msg = (data && (data.error || data.message)) ? (data.error || data.message) : `${res.status} ${res.statusText}`;
    throw new Error(msg);
  }
  return data;
}

export const api = {
  // auth
  login: (username, password) =>
    request('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    }),

  me: () => request('/api/auth/me'),

  // lr2
  ping: () => request('/api/ping'),

  // lr4 list
  assetsList: (skip = 0, take = 50) => request(`/api/assets/list?skip=${skip}&take=${take}`),

  // lr4 crud
  assetCreate: (body) =>
    request('/api/assets', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),

  assetDelete: (id) =>
    request(`/api/assets/${id}`, {
      method: 'DELETE',
    }),

  // lr4 search (multipart)
  assetSearch: async ({ file, k = 12, threshold = 0.35 }) => {
    const token = getToken();
    const fd = new FormData();
    fd.append('image', file);
    fd.append('k', String(k));
    fd.append('threshold', String(threshold));

    const res = await fetch('/api/assets/search', {
      method: 'POST',
      headers: token ? { Authorization: `Bearer ${token}` } : undefined,
      body: fd,
    });

    const text = await res.text();
    let data = null;
    try { data = text ? JSON.parse(text) : null; } catch {}

    if (!res.ok) {
      const msg = (data && (data.error || data.message)) ? (data.error || data.message) : `${res.status} ${res.statusText}`;
      throw new Error(msg);
    }
    return data;
  },
};
