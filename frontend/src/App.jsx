import { useCallback, useEffect, useRef, useState } from 'react'
import Owner from './Owner.jsx'
import Analyst from './Analyst.jsx'
import Simulator from './Simulator.jsx'
import { BrandMark, Icon } from './ui.jsx'

const when = iso => (iso ? new Date(iso).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : null)

const NAV_ITEMS = [
  { id: 'owner', label: 'Store overview', icon: 'store' },
  { id: 'analyst', label: 'Model workbench', icon: 'chart' },
  { id: 'simulator', label: 'Simulator', icon: 'sliders' },
]

export default function App() {
  const [tab, setTab] = useState('owner')
  const [state, setState] = useState({ status: 'loading', progress: 0, data_source: 'synthetic' })
  const [data, setData] = useState({})
  const [uploadError, setUploadError] = useState('')
  const fileRef = useRef(null)
  const stopRef = useRef(false)
  const timerRef = useRef(null)

  const poll = useCallback(async function run() {
    try {
      const status = await (await fetch('/api/status')).json()
      if (stopRef.current) return
      if (status.status === 'ready') {
        const [owner, analyst] = await Promise.all([
          fetch('/api/owner').then(response => response.json()),
          fetch('/api/analyst').then(response => response.json()),
        ])
        setData({ owner, analyst })
        setState({ status: 'ready', run_id: status.run_id, trained_at: status.trained_at, duration_s: status.duration_s, data_source: status.data_source })
      } else if (status.status === 'error') {
        setState({ status: 'error', error: status.error, data_source: status.data_source })
      } else if (status.status === 'untrained') {
        setState({ status: 'untrained', data_source: status.data_source })
      } else {
        setState(status)
        timerRef.current = setTimeout(run, 1200)
      }
    } catch {
      setState({ status: 'offline' })
      timerRef.current = setTimeout(run, 2500)
    }
  }, [])

  useEffect(() => {
    stopRef.current = false
    poll()
    return () => { stopRef.current = true; clearTimeout(timerRef.current) }
  }, [poll])

  const startTraining = useCallback((endpoint, body) => {
    setUploadError('')
    setState(current => ({ ...current, status: 'training', progress: 0, retraining: true }))
    fetch(endpoint, {
      method: 'POST',
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    })
      .then(response => response.json())
      .then(payload => {
        if (payload && payload.ok === false && payload.error) setState({ status: 'error', error: payload.error })
        else poll()
      })
      .catch(() => setState({ status: 'offline' }))
  }, [poll])

  const handleCsvUpload = async event => {
    const file = event.target.files?.[0]
    event.target.value = ''
    if (!file) return
    setUploadError('')
    const form = new FormData()
    form.append('file', file)
    setState(current => ({ ...current, status: 'training', progress: 0, retraining: true }))
    try {
      const response = await fetch('/api/upload', { method: 'POST', body: form })
      const payload = await response.json().catch(() => ({}))
      if (!response.ok || payload.ok === false) {
        setUploadError(payload.error || 'Could not process uploaded CSV.')
        poll()
        return
      }
      poll()
    } catch {
      setUploadError('Upload failed — check that the backend is running.')
      poll()
    }
  }

  const retrain = useCallback(() => startTraining('/api/retrain'), [startTraining])
  const training = state.status === 'training'
  const isSynthetic = !state.data_source || state.data_source === 'synthetic'

  return (
    <div className="app-shell">
      <header className="appbar">
        <div className="appbar-inner">
          <button type="button" className="brand" onClick={() => setTab('owner')} aria-label="Go to store overview">
            <BrandMark size={32} />
            <span className="brand-copy"><b>StockSense</b><small>Demand forecasting and inventory</small></span>
          </button>

          <nav className="tabs" aria-label="Primary navigation">
            {NAV_ITEMS.map(item => <button key={item.id} className={'tab ' + (tab === item.id ? 'on' : '')}
              onClick={() => setTab(item.id)}>
              <Icon name={item.icon} size={15} /><span>{item.label}</span>
            </button>)}
          </nav>
        </div>
      </header>

      <main className="app-main">
        <div className="contextbar">
          <div className="context-left">
            <span className="demo-pill">{isSynthetic ? 'Demo data' : 'Real CSV data'}</span>
            <span className="context-text">
              {isSynthetic ? 'Synthetic supermarket sales' : `Dataset: ${state.data_source}`}
              {state.status === 'ready' && when(state.trained_at) ? ` · models trained ${when(state.trained_at)}` : ''}
            </span>
          </div>
          <div className="context-actions">
            <input ref={fileRef} type="file" accept=".csv" hidden onChange={handleCsvUpload} />
            <button type="button" className="ow-btn ow-btn-ghost" onClick={() => fileRef.current?.click()} disabled={training}>
              <Icon name="upload" size={14} /> Upload CSV
            </button>
            {state.status === 'ready' && (
              <button type="button" className="ow-btn ow-btn-ghost" onClick={retrain} disabled={training}>
                <Icon name="refresh" size={14} /> Retrain models
              </button>
            )}
          </div>
        </div>

        {uploadError && <div className="ow-form-error" role="alert" style={{ marginBottom: 14 }}>{uploadError}</div>}

        {tab === 'simulator' ? (
          <Simulator />
        ) : state.status === 'ready' ? (
          tab === 'owner'
            ? <Owner d={data.owner} />
            : <Analyst d={data.analyst} run={{ run_id: state.run_id, trained_at: state.trained_at }} />
        ) : (
          <div className="load">
            {state.status === 'untrained' ? (
              <>
                <span className="load-icon"><Icon name="chart" size={22} /></span>
                <h2>No forecasts yet</h2>
                <p className="sub">Train on the demo catalog or upload your own daily sales CSV.</p>
                <div style={{ display: 'flex', gap: 8, justifyContent: 'center', marginTop: 16 }}>
                  <button className="ow-btn ow-btn-primary" onClick={() => startTraining('/api/train', { source: 'synthetic' })}>Train demo models</button>
                  <button className="ow-btn ow-btn-ghost" onClick={() => fileRef.current?.click()}>Upload CSV</button>
                </div>
              </>
            ) : (
              <>
                <span className="load-icon"><Icon name={state.status === 'offline' ? 'database' : state.status === 'error' ? 'alert' : 'clock'} size={22} /></span>
                <h2>{state.status === 'offline' ? 'Backend unavailable' : state.status === 'error' ? 'Training failed' : state.retraining ? 'Training models…' : 'Loading…'}</h2>
                <p className="sub">{state.status === 'offline'
                  ? 'Start the backend with: cd backend && python app.py'
                  : state.error || 'The four models are being fitted and validated for each product. This can take a few minutes.'}</p>
                <div className="bar"><i style={{ width: (state.progress || 3) + '%' }} /></div>
              </>
            )}
          </div>
        )}
      </main>
    </div>
  )
}
