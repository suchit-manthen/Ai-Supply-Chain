import { useState } from 'react'
import { BrandMark, Icon } from './ui.jsx'

export const DEMO_ACCOUNTS = {
  owner: {
    role: 'owner',
    roleLabel: 'Store owner',
    name: 'Maya Chen',
    initials: 'MC',
    email: 'owner@stocksense.demo',
    password: 'owner123',
    workspace: 'Greenway Market',
    note: 'Inventory, demand and reorder planning',
  },
  analyst: {
    role: 'analyst',
    roleLabel: 'Analyst',
    name: 'Alex Rivera',
    initials: 'AR',
    email: 'analyst@stocksense.demo',
    password: 'analyst123',
    workspace: 'Forecasting',
    note: 'Model evaluation and monitoring',
  },
}

const SESSION_KEY = 'stocksense.session.v1'

export function createSession(account) {
  return {
    role: account.role,
    roleLabel: account.roleLabel,
    name: account.name,
    initials: account.initials,
    email: account.email,
    workspace: account.workspace,
    signedInAt: new Date().toISOString(),
  }
}

export function readSession() {
  try {
    const raw = window.localStorage.getItem(SESSION_KEY)
    if (!raw) return null
    const session = JSON.parse(raw)
    if (!session || !DEMO_ACCOUNTS[session.role] || !session.email) return null
    return session
  } catch {
    return null
  }
}

export function saveSession(session) {
  try {
    window.localStorage.setItem(SESSION_KEY, JSON.stringify(session))
  } catch {
    // Storage can be blocked in a private browser; the in-memory session still works.
  }
}

export function clearSession() {
  try {
    window.localStorage.removeItem(SESSION_KEY)
  } catch {
    // Ignore storage access failures on sign-out.
  }
}

function RoleOption({ account, selected, onSelect }) {
  return <button type="button" role="radio" aria-checked={selected}
    className={`role-option ${selected ? 'on' : ''}`} onClick={() => onSelect(account.role)}>
    <span className="role-option-title">
      <Icon name={account.role === 'owner' ? 'store' : 'chart'} size={15} />
      <b>{account.roleLabel}</b>
    </span>
    <small>{account.note}</small>
    <span className="role-creds">{account.email} · {account.password}</span>
  </button>
}

export default function Login({ onSignIn }) {
  const [role, setRole] = useState('owner')
  const [email, setEmail] = useState(DEMO_ACCOUNTS.owner.email)
  const [password, setPassword] = useState(DEMO_ACCOUNTS.owner.password)
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')

  const chooseRole = nextRole => {
    const account = DEMO_ACCOUNTS[nextRole]
    setRole(nextRole)
    setEmail(account.email)
    setPassword(account.password)
    setShowPassword(false)
    setError('')
  }

  const submit = event => {
    event.preventDefault()
    const normalizedEmail = email.trim().toLowerCase()
    if (!normalizedEmail || !password) {
      setError('Enter your email address and password.')
      return
    }
    const account = Object.values(DEMO_ACCOUNTS).find(item => item.email === normalizedEmail && item.password === password)
    if (!account) {
      setError('Those details do not match a demo account.')
      return
    }
    if (account.role !== role) {
      setError(`Select the ${account.roleLabel} workspace to use these credentials.`)
      return
    }
    setError('')
    onSignIn(account)
  }

  return <div className="auth-page">
    <div className="auth-card">
      <div className="auth-brand">
        <BrandMark size={28} />
        <div><b>StockSense</b><small>Demand forecasting and inventory</small></div>
      </div>

      <h1>Sign in</h1>
      <p className="auth-sub">Select a workspace to open the demo.</p>

      <div className="role-options" role="radiogroup" aria-label="Workspace">
        {Object.values(DEMO_ACCOUNTS).map(account => <RoleOption key={account.role} account={account} selected={role === account.role} onSelect={chooseRole} />)}
      </div>

      <form className="auth-form" onSubmit={submit} noValidate>
        <label htmlFor="login-email">Email address
          <input id="login-email" className="auth-input" type="email" autoComplete="username"
            value={email} onChange={event => { setEmail(event.target.value); setError('') }} />
        </label>
        <label htmlFor="login-password">Password
          <span className="auth-password">
            <input id="login-password" className="auth-input" type={showPassword ? 'text' : 'password'} autoComplete="current-password"
              value={password} onChange={event => { setPassword(event.target.value); setError('') }} />
            <button type="button" onClick={() => setShowPassword(value => !value)}>{showPassword ? 'Hide' : 'Show'}</button>
          </span>
        </label>
        {error && <div className="auth-error" role="alert">{error}</div>}
        <button className="auth-submit" type="submit">Sign in</button>
      </form>

      <p className="auth-note">Demo credentials are filled automatically. The session is stored in this browser only and is not production authentication.</p>
    </div>
    <p className="auth-foot">StockSense demo</p>
  </div>
}
