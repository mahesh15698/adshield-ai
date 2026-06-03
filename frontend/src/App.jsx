import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import axios from 'axios';
import './style.css';

const API = 'http://127.0.0.1:8000/api';

function App() {
  const [file, setFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState('');
  const [audit, setAudit] = useState(null);
  const [form, setForm] = useState({
    brand_name: 'Acme Skincare',
    influencer_name: 'Jane Creator',
    video_description: 'Influencer promotes a skincare product received from the brand.',
    caption: 'Thanks Acme for the free product. This cream is amazing!',
    video_length_seconds: 5,
    received_free_product: true,
    paid_partnership: false,
    disclosure_visible_in_video: false,
    disclosure_in_caption: false,
  });

  const uploadDocument = async () => {
    if (!file) return;
    const data = new FormData();
    data.append('file', file);
    const response = await axios.post(`${API}/documents/upload`, data);
    setUploadStatus(`${response.data.filename} indexed with ${response.data.characters_extracted} characters`);
  };

  const runAudit = async () => {
    const payload = { ...form, video_length_seconds: Number(form.video_length_seconds) };
    const response = await axios.post(`${API}/audits/run`, payload);
    setAudit(response.data);
  };

  const update = (key, value) => setForm(prev => ({ ...prev, [key]: value }));

  return <main className="container">
    <h1>Brand Guardian AI</h1>
    <p className="subtitle">Multi-agent compliance auditor with document ingestion, exception handling, human review, and knowledge graph.</p>

    <section className="card">
      <h2>1. Upload compliance PDF</h2>
      <input type="file" accept="application/pdf" onChange={e => setFile(e.target.files[0])} />
      <button onClick={uploadDocument}>Upload & Index</button>
      {uploadStatus && <p className="success">{uploadStatus}</p>}
    </section>

    <section className="card grid">
      <h2>2. Campaign audit input</h2>
      <input value={form.brand_name} onChange={e => update('brand_name', e.target.value)} placeholder="Brand name" />
      <input value={form.influencer_name} onChange={e => update('influencer_name', e.target.value)} placeholder="Influencer name" />
      <textarea value={form.video_description} onChange={e => update('video_description', e.target.value)} />
      <textarea value={form.caption} onChange={e => update('caption', e.target.value)} />
      <input type="number" value={form.video_length_seconds} onChange={e => update('video_length_seconds', e.target.value)} />
      <label><input type="checkbox" checked={form.received_free_product} onChange={e => update('received_free_product', e.target.checked)} /> Received free product</label>
      <label><input type="checkbox" checked={form.disclosure_visible_in_video} onChange={e => update('disclosure_visible_in_video', e.target.checked)} /> Disclosure visible in video</label>
      <label><input type="checkbox" checked={form.disclosure_in_caption} onChange={e => update('disclosure_in_caption', e.target.checked)} /> Disclosure in caption</label>
      <button onClick={runAudit}>Run Compliance Audit</button>
    </section>

    {audit && <section className="card">
      <h2>3. Audit result</h2>
      <div className="score">Risk Score: {audit.risk_score}/100</div>
      <p><b>Status:</b> {audit.status}</p>
      <p>{audit.summary}</p>
      {audit.violations.map((v, idx) => <div className="violation" key={idx}>
        <h3>{v.rule} — {v.severity}</h3>
        <p>{v.issue}</p>
        <p><b>Fix:</b> {v.recommendation}</p>
        {v.evidence.map((e, i) => <blockquote key={i}>{e.source} page {e.page}: {e.text}</blockquote>)}
      </div>)}
      {audit.human_review_required && <button>Approve after Human Review</button>}
    </section>}
  </main>;
}

createRoot(document.getElementById('root')).render(<App />);
