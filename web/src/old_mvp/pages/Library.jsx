import React, { useEffect, useState } from 'react';
import { api } from '../api.js';

export default function Library() {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [err, setErr] = useState('');

  const [name, setName] = useState('');
  const [url, setUrl] = useState('');
  const [thumbUrl, setThumbUrl] = useState('');
  const [tags, setTags] = useState('');

  const load = async () => {
    setErr('');
    const data = await api.assetsList(0, 50); // {items,total}
    setItems(data.items || []);
    setTotal(data.total || 0);
  };

  useEffect(() => { load().catch(e => setErr(e.message)); }, []);

  const add = async () => {
    setErr('');
    try {
      await api.assetCreate({ name, url, thumbUrl, tags });
      setName(''); setUrl(''); setThumbUrl(''); setTags('');
      await load();
    } catch (e) {
      setErr(e.message);
    }
  };

  const del = async (id) => {
    setErr('');
    try {
      await api.assetDelete(id);
      await load();
    } catch (e) {
      setErr(e.message);
    }
  };

  return (
    <div style={{ fontFamily: 'system-ui' }}>
      <h2>Каталог ассетов (ЛР4 CRUD, ЛР7 интеграция)</h2>
      {err && <div style={{ color: 'tomato' }}>{err}</div>}
      <div style={{ opacity: 0.75 }}>Всего: {total}</div>

      <div style={{ marginTop: 12, padding: 12, border: '1px solid #333', borderRadius: 10 }}>
        <h3 style={{ marginTop: 0 }}>Добавить ассет</h3>
        <div style={{ display: 'grid', gap: 8, gridTemplateColumns: '1fr 1fr' }}>
          <input value={name} onChange={(e) => setName(e.target.value)} placeholder="name (обяз.)" />
          <input value={url} onChange={(e) => setUrl(e.target.value)} placeholder="url" />
          <input value={thumbUrl} onChange={(e) => setThumbUrl(e.target.value)} placeholder="thumbUrl" />
          <input value={tags} onChange={(e) => setTags(e.target.value)} placeholder="tags" />
        </div>
        <button onClick={add} style={{ marginTop: 10 }}>Добавить</button>
      </div>

      <div style={{ marginTop: 14, display: 'grid', gap: 10 }}>
        {items.map(it => (
          <div key={it.id} style={{ padding: 10, border: '1px solid #333', borderRadius: 10, display: 'flex', gap: 10, alignItems: 'center' }}>
            <div style={{ minWidth: 220 }}>
              <div><b>{it.name}</b></div>
              <div style={{ fontSize: 12, opacity: 0.8 }}>{it.id}</div>
              <div style={{ fontSize: 12, opacity: 0.8 }}>{it.tags}</div>
            </div>
            <div style={{ flex: 1, fontSize: 12, opacity: 0.8, wordBreak: 'break-all' }}>{it.url}</div>
            <button onClick={() => del(it.id)} style={{ background: '#3a1a1a', color: 'white' }}>Удалить</button>
          </div>
        ))}
      </div>
    </div>
  );
}
