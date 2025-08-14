import React, { useEffect, useState } from 'react';

export default function History() {
  const [items, setItems] = useState([]);

  useEffect(() => {
    fetchItems();
    const t = setInterval(fetchItems, 5000);
    return () => clearInterval(t);
  }, []);

  async function fetchItems() {
    try {
      const res = await fetch('/transcriptions');
      const data = await res.json();
      setItems(data);
    } catch (e) {
      console.error(e);
    }
  }

  async function view(id) {
    try {
      const res = await fetch(`/status/${id}`);
      const d = await res.json();
      alert(JSON.stringify(d, null, 2));
    } catch (e) {
      alert('Error: ' + e);
    }
  }

  return (
    <div>
      <h3>Historial</h3>
      <ul>
        {items.map(it => (
          <li key={it.id}>
            {it.filename} — {it.status}
            <button onClick={() => view(it.id)} style={{ marginLeft: 8 }}>Ver</button>
          </li>
        ))}
      </ul>
    </div>
  );
}
