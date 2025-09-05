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

// Removed onHealth and onIndex functions as per requirements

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

async function onConversation(){
  const code = document.getElementById('code').textContent.trim();
  const question = document.getElementById('conversation').value.trim();
  
  if (!code) { setText('conversationResponse', 'Please generate code first.'); return; }
  if (!question) { setText('conversationResponse', 'Please enter a question.'); return; }
  
  setText('conversationResponse', 'Analyzing code...');
  
  const res = await api('/api/conversation', { 
    method: 'POST', 
    body: { code: code, question: question } 
  });
  
  if (!res.ok) { 
    setText('conversationResponse', `Error (${res.status}): ${res.data?.error || 'Unknown error'}`); 
    return; 
  }
  
  const r = res.data || {};
  let response = r.analysis || 'No analysis available';
  
  // If there are errors, highlight them
  if (r.has_errors) {
    response = `⚠️ Issues found in code:\n\n${response}`;
  } else {
    response = `✅ Code analysis:\n\n${response}`;
  }
  
  setText('conversationResponse', response);
}

window.addEventListener('DOMContentLoaded', () => {
  document.getElementById('btnAsk').addEventListener('click', onAsk);
  document.getElementById('btnConversation').addEventListener('click', onConversation);
});


