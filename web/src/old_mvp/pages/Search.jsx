import React, { useState } from 'react';
import { api } from '../api.js';

export default function Search() {
  const [file, setFile] = useState(null);
  const [k, setK] = useState(12);
  const [threshold, setThreshold] = useState(0.35);
  const [err, setErr] = useState('');
  const [results, setResults] = useState([]);

  const run = async () => {
    setErr('');
    setResults([]);
    try {
      if (!file) throw new Error('Выбери файл');
      const data = await api.assetSearch({ file, k, threshold });
      setResults(Array.isArray(data?.topK) ? data.topK : []);
    } catch (e) {
      setErr(e.message);
    }
  };

  return (
    <div style={{ fontFamily: 'system-ui' }}>
      <h2>Поиск по изображению (интеграция фронт→бэк)</h2>
      {err && <div style={{ color: 'tomato' }}>{err}</div>}

      <div style={{ display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap' }}>
        <input type="file" accept="image/*" onChange={(e) => setFile(e.target.files?.[0] || null)} />
        <label>N <input type="number" value={k} onChange={(e) => setK(parseInt(e.target.value || '12', 10))} style={{ width: 70 }} /></label>
        <label>Порог <input type="number" step="0.01" value={threshold} onChange={(e) => setThreshold(parseFloat(e.target.value || '0.35'))} style={{ width: 90 }} /></label>
        <button onClick={run}>Искать</button>
      </div>

      <div style={{ marginTop: 14 }}>
        <h3>Результаты</h3>
        {!results.length && <div style={{ opacity: 0.7 }}>Пока пусто</div>}
        {results.map((r, idx) => (
          <div key={(r.id || 'x') + idx} style={{ padding: 8, border: '1px solid #333', borderRadius: 10, marginBottom: 8 }}>
            <div><b>{r.name || r.meta?.name || r.id}</b></div>
            <div style={{ fontSize: 12, opacity: 0.8 }}>score: {r.score}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
