import { useCallback, useEffect, useRef, useState } from 'react'
import Owner from './Owner.jsx'
import Analyst from './Analyst.jsx'
import Simulator from './Simulator.jsx'
import Login, { clearSession, createSession, readSession, saveSession } from './Login.jsx'
import { BrandMark, Icon } from './ui.jsx'

const when = iso => (iso ? new Date(iso).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : null)

const NAV_ITEMS = {
  owner: [
    { id: 'owner', label: 'Store overview', icon: 'store' },
  ],
  analyst: [
    { id: 'analyst', label: 'Model workbench', icon: 'chart' },
    { id: 'simulator', label: 'Simulator', icon: 'sliders' },
  ],
}

function LoginScreen({ onSignIn }) {
  return <Login onSignIn={account => onSignIn(createSession(account))} />
}

export default function App() {
  const [user, setUser] = useState(readSession)

  const signIn = session => {
    saveSession(session)
    setUser(session)
  }

  const signOut = () => {
    clearSession()
    setUser(null)
  }

  if (!user) return <LoginScreen onSignIn={signIn} />
  return <Workspace key={user.email} user={user} onSignOut={signOut} />
}

function Workspace({ user, onSignOut }) {
  const defaultTab = user.role === 'analyst' ? 'analyst' : 'owner'
  const [tab, setTab] = useState(defaultTab)
  const [state, setState] = useState({ status: 'loading', progress: 0, data_source: 'synthetic' })
  const [data, setData] = useState({})
  const stopRef = useRef(false)
  const timerRef = useRef(null)
  const navItems = NAV_ITEMS[user.role] || NAV_ITEMS.owner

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

  const retrain = useCallback(() => startTraining('/api/retrain'), [startTraining])

  const training = state.status === 'training'

  return (
    <div className="app-shell">
      <header className="appbar">
        <div className="appbar-inner">
          <button type="button" className="brand" onClick={() => setTab(defaultTab)} aria-label="Go to workspace home">
            <BrandMark size={40} />
            <span className="brand-copy"><b>StockSense</b><small>Demand forecasting and inventory</small></span>
          </button>

          <nav className="tabs" aria-label="Primary navigation">
            {navItems.map(item => <button key={item.id} className={'tab ' + (tab === item.id ? 'on' : '')}
              onClick={() => setTab(item.id)}>
              <Icon name={item.icon} size={16} /><span>{item.label}</span>
            </button>)}
          </nav>

          <div className="appbar-actions">
            <div className="account">
              <span className={`avatar ${user.role}`}>{user.initials || user.name?.slice(0, 2)?.toUpperCase() || 'SS'}</span>
              <span className="account-copy"><b>{user.name}</b><small>{user.roleLabel}</small></span>
              <button type="button" className="signout" onClick={onSignOut} title="Sign out"><Icon name="logout" size={16} /><span>Sign out</span></button>
            </div>
          </div>
        </div>
      </header>

      <main className="app-main">
        <div className="contextbar">
          <div className="context-left">
            <span className="demo-pill">Demo data</span>
            <span className="context-text">Synthetic supermarket sales{state.status === 'ready' && when(state.trained_at) ? ` · models trained ${when(state.trained_at)}` : ''}</span>
          </div>
          <div className="context-actions">
            {state.status === 'ready' && user.role === 'analyst' &&
              <button type="button" className="ow-btn ow-btn-ghost" onClick={() => startTraining('/api/train', { source: 'synthetic' })} disabled={training}>
                <Icon name="refresh" size={14} /> Retrain models
              </button>}
          </div>
        </div>

        {tab === 'simulator' ? (
          <Simulator />
        ) : state.status === 'ready' ? (
          tab === 'owner'
            ? <Owner d={data.owner} onRetrain={retrain} />
            : <Analyst d={data.analyst} run={{ run_id: state.run_id, trained_at: state.trained_at }} />
        ) : (
          <div className="load">
            {state.status === 'untrained' ? (
              <>
                <span className="load-icon"><Icon name="chart" size={22} /></span>
                <h2>No forecasts yet</h2>
                <p className="sub">Train the four models on the demo catalog to populate the dashboard.</p>
                <button className="ow-btn ow-btn-primary" onClick={() => startTraining('/api/train', { source: 'synthetic' })}>Train models</button>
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
