import React, { useState } from 'react';
import { api } from '../api.js';

export default function Login({ onSuccess }) {
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('1234');
  const [err, setErr] = useState('');
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setErr('');
    setLoading(true);
    try {
      const data = await api.login(username, password); // { token, username }
      if (!data?.token) throw new Error('Нет token в ответе');
      localStorage.setItem('token', data.token);
      onSuccess();
    } catch (e2) {
      setErr(e2.message || String(e2));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'grid', placeItems: 'center', fontFamily: 'system-ui' }}>
      <div style={{ width: 360, padding: 16, border: '1px solid #333', borderRadius: 12 }}>
        <h2 style={{ marginTop: 0 }}>Вход</h2>

        <form onSubmit={submit} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="username" />
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="password" />
          <button disabled={loading}>{loading ? 'Вхожу…' : 'Войти'}</button>
          {err && <div style={{ color: 'tomato' }}>{err}</div>}
          <div style={{ fontSize: 12, opacity: 0.7 }}>
            ЛР7: UI логина + токен в localStorage + дальше запросы идут через proxy /api → 5001
          </div>
        </form>
      </div>
    </div>
  );
}
