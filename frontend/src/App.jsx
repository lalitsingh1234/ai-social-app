import React, {useEffect, useState} from 'react'

const API_BASE = 'http://localhost:8000/api'

export default function App(){
  const [models, setModels] = useState({})
  const [model, setModel] = useState('mock-image-video')
  const [prompt, setPrompt] = useState('A serene landscape with neon colors')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(()=>{
    fetch(`${API_BASE}/models`).then(r=>r.json()).then(setModels).catch(()=>setModels({}))
  },[])

  async function genImage(){
    setLoading(true)
    setResult(null)
    const resp = await fetch(`${API_BASE}/generate/image`, {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({prompt, model})
    })
    const j = await resp.json()
    setResult({mime: j.mime, data: j.data})
    setLoading(false)
  }

  async function genVideo(){
    setLoading(true)
    setResult(null)
    const resp = await fetch(`${API_BASE}/generate/video`, {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({prompt, model, frames: 8})
    })
    const j = await resp.json()
    setResult({mime: j.mime, data: j.data})
    setLoading(false)
  }

  return (
    <div style={{fontFamily:'Arial, sans-serif', padding:20}}>
      <h1>AI Social — Prototype</h1>
      <div style={{display:'flex', gap:20}}>
        <div style={{flex:1}}>
          <label>Model</label>
          <select value={model} onChange={e=>setModel(e.target.value)} style={{width:'100%', padding:8}}>
            {Object.keys(models).length===0 && <option value="mock-image-video">mock-image-video</option>}
            {Object.entries(models).map(([k,v])=> (
              <option key={k} value={k}>{k} — {v.description || v.type}</option>
            ))}
          </select>

          <label style={{marginTop:12, display:'block'}}>Prompt</label>
          <textarea value={prompt} onChange={e=>setPrompt(e.target.value)} rows={4} style={{width:'100%', padding:8}} />

          <div style={{marginTop:12, display:'flex', gap:8}}>
            <button onClick={genImage} disabled={loading} style={{padding:'8px 12px'}}>Generate Image</button>
            <button onClick={genVideo} disabled={loading} style={{padding:'8px 12px'}}>Generate Short Video (GIF)</button>
          </div>
        </div>

        <div style={{width:420}}>
          <h3>Result</h3>
          {loading && <div>Generating…</div>}
          {!loading && !result && <div>No result yet</div>}
          {result && (
            <div>
              {result.mime.startsWith('image') && (
                <img alt="generated" src={`data:${result.mime};base64,${result.data}`} style={{maxWidth:'100%'}} />
              )}
              {/* video/gif will also render via img for prototype */}
            </div>
          )}
        </div>
      </div>

      <hr style={{marginTop:24}}/>
      <small>Backend expected at http://localhost:8000 — update <code>API_BASE</code> in <code>frontend/src/App.jsx</code> if needed.</small>
    </div>
  )
}
