import React, { useEffect, useState } from 'react';
import { Routes, Route, NavLink, Navigate } from 'react-router-dom';
import { api } from './api.js';

import Login from './pages/Login.jsx';
import Library from './pages/Library.jsx';
import Search from './pages/Search.jsx';
import UnityPage from './pages/Unity.jsx';

function Nav({ onLogout, user }) {
  const linkStyle = ({ isActive }) => ({
    padding: '6px 10px',
    borderRadius: 8,
    textDecoration: 'none',
    color: 'white',
    background: isActive ? '#333' : 'transparent',
  });

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: 10, borderBottom: '1px solid #333' }}>
      <b>Asset Similarity</b>
      <NavLink to="/" style={linkStyle} end>Поиск</NavLink>
      <NavLink to="/library" style={linkStyle}>Каталог</NavLink>
      <NavLink to="/unity" style={linkStyle}>Unity</NavLink>

      <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: 10, opacity: 0.85 }}>
        <span style={{ fontSize: 12 }}>user: {user?.username || 'admin'}</span>
        <button onClick={onLogout}>Выйти</button>
      </div>
    </div>
  );
}

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || '');
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const run = async () => {
      setChecking(true);
      if (!token) { setUser(null); setChecking(false); return; }

      try {
        const me = await api.me(); // требует Authorization
        setUser(me);
      } catch {
        localStorage.removeItem('token');
        setToken('');
        setUser(null);
      } finally {
        setChecking(false);
      }
    };
    run();
  }, [token]);

  const logout = () => {
    localStorage.removeItem('token');
    setToken('');
    setUser(null);
  };

  if (checking) return <div style={{ padding: 16, fontFamily: 'system-ui' }}>Проверяю токен…</div>;

  // если нет токена — только логин
  if (!token) return <Login onSuccess={() => setToken(localStorage.getItem('token') || '')} />;

  return (
    <div style={{ minHeight: '100vh', background: '#111', color: 'white' }}>
      <Nav onLogout={logout} user={user} />
      <div style={{ padding: 14 }}>
        <Routes>
          <Route path="/" element={<Search />} />
          <Route path="/library" element={<Library />} />
          <Route path="/unity" element={<UnityPage />} />
          <Route path="/login" element={<Navigate to="/" replace />} />
          <Route path="*" element={<div>Страница не найдена</div>} />
        </Routes>
      </div>
    </div>
  );
}
