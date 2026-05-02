import React, { useState } from 'react';
import { api } from '../api.js';

export default function UnityPage() {
  const [data, setData] = useState(null);
  const [err, setErr] = useState('');

  const ping = async () => {
    setErr('');
    setData(null);
    try {
      const d = await api.ping();
      setData(d);
    } catch (e) {
      setErr(e.message);
    }
  };

  return (
    <div style={{ fontFamily: 'system-ui' }}>
      <h2>Unity Connect</h2>
      <button onClick={ping}>Проверить /api/ping</button>
      {err && <div style={{ color: 'tomato' }}>{err}</div>}
      {data && <pre style={{ marginTop: 10, padding: 10, border: '1px solid #333', borderRadius: 10 }}>{JSON.stringify(data, null, 2)}</pre>}
      <div style={{ marginTop: 10, fontSize: 12, opacity: 0.75 }}>
        Для Unity потом будет GET /api/packs/{packName} (в следующих лабах).
      </div>
    </div>
  );
}
