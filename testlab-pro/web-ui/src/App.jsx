import { useEffect, useState } from 'react'

export default function App() {
  const [devices, setDevices] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const apiFetch = async (path) => {
    setError('')
    try {
      const r = await fetch(path)
      if (!r.ok) throw new Error(`HTTP ${r.status}`)
      return await r.json()
    } catch (e) {
      setError(e.message || 'fetch failed')
      return null
    }
  }

  const refresh = async () => {
    setLoading(true)
    const d = await apiFetch('/api/devices')
    if (Array.isArray(d)) setDevices(d)
    setLoading(false)
  }

  useEffect(() => { refresh() }, [])

  return (
    <div style={{fontFamily:'Inter, system-ui, sans-serif', padding:24, maxWidth:800}}>
      <h1 style={{marginBottom:8}}>TestLab Control Panel</h1>
      <div style={{marginBottom:16, opacity:0.8}}>
        <strong>API OK</strong> • Proxy: <code>/api/* → http://localhost:8085</code>
      </div>

      <button onClick={refresh} disabled={loading}
        style={{padding:'8px 12px', borderRadius:8, border:'1px solid #ddd', cursor:'pointer'}}>
        {loading ? 'Refreshing…' : 'Refresh Devices'}
      </button>

      {error && <div style={{color:'crimson', marginTop:12}}>Error: {error}</div>}

      <h2 style={{marginTop:20}}>Connected Devices <span style={{opacity:0.7}}>({devices.length})</span></h2>

      {devices.length === 0 ? (
        <div style={{opacity:0.7}}>No devices found (ya devices step pending)</div>
      ) : (
        <ul>
          {devices.map((d, i) => (
            <li key={i} style={{marginBottom:6}}>
              <strong>{d.model}</strong> — {d.brand} • Android {d.version} • <code>{d.serial}</code> • {d.state}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
