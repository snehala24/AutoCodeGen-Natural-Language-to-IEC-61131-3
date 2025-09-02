async function api(path, opts = {}) {
  const base = window.BACKEND?.baseUrl || 'http://127.0.0.1:5000';
  const res = await fetch(base + path, {
    method: opts.method || 'GET',
    headers: { 'Content-Type': 'application/json', ...(opts.headers || {}) },
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  });
  const text = await res.text();
  try { return { ok: res.ok, status: res.status, data: JSON.parse(text) }; }
  catch { return { ok: res.ok, status: res.status, data: text }; }
}

function setText(id, text) { const el = document.getElementById(id); if (el) el.textContent = text || ''; }
function setHTML(id, html) { const el = document.getElementById(id); if (el) el.innerHTML = html || ''; }
function escapeHtml(s){ return (s||'').replace(/[&<>]/g, c=>({ '&':'&amp;','<':'&lt;','>':'&gt;' }[c])); }

async function onHealth(){
  setText('status', 'Checking backend...');
  const res = await api('/health');
  setText('status', res.ok ? 'Backend OK' : `Backend error (${res.status})`);
}

async function onIndex(){
  setText('status', 'Building index (this can take a while)...');
  const res = await api('/api/index', { method: 'POST' });
  if (res.ok) setText('status', `Index built: ${res.data?.chunks||0} chunks`);
  else setText('status', `Index error (${res.status})`);
}

async function onAsk(){
  const q = document.getElementById('query').value.trim();
  if (!q) { setText('status', 'Enter a requirement first.'); return; }
  setText('status', 'Generating...');
  const t0 = performance.now();
  const res = await api('/api/ask', { method: 'POST', body: { query: q } });
  const ms = Math.round(performance.now() - t0);
  setText('elapsed', `${ms} ms`);
  if (!res.ok) { setText('status', `Error (${res.status})`); return; }
  const r = res.data || {};
  setText('validation', r.iec_validation || '');
  setText('code', r.answer || '');
  setText('status', 'Done');
}

window.addEventListener('DOMContentLoaded', () => {
  document.getElementById('btnHealth').addEventListener('click', onHealth);
  document.getElementById('btnIndex').addEventListener('click', onIndex);
  document.getElementById('btnAsk').addEventListener('click', onAsk);
});


