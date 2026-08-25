import { useState } from 'react'
import { api } from './api'

const detectedTz = Intl.DateTimeFormat().resolvedOptions().timeZone

export default function AuthForm({ onSuccess }) {
  const [mode, setMode] = useState('login') // 'login' | 'register'
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [timezone, setTimezone] = useState(detectedTz)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const result =
        mode === 'login'
          ? await api.login({ email, password })
          : await api.register({ email, password, timezone })
      onSuccess(result)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 10, maxWidth: 320 }}>
      <h2>{mode === 'login' ? 'Log in' : 'Register'}</h2>

      <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      <input
        type="password"
        placeholder="Password (min 8 chars)"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        required
      />

      {mode === 'register' && (
        <label style={{ fontSize: 13 }}>
          Timezone (IANA)
          <input value={timezone} onChange={(e) => setTimezone(e.target.value)} required />
          <div style={{ color: '#666', fontSize: 12 }}>Auto-detected: {detectedTz}</div>
        </label>
      )}

      {error && <div style={{ color: 'crimson', fontSize: 13 }}>{error}</div>}

      <button type="submit" disabled={loading}>
        {loading ? 'Please wait...' : mode === 'login' ? 'Log in' : 'Register'}
      </button>

      <button type="button" onClick={() => setMode(mode === 'login' ? 'register' : 'login')} style={{ background: 'none', border: 'none', color: '#0066cc', cursor: 'pointer' }}>
        {mode === 'login' ? "Need an account? Register" : 'Have an account? Log in'}
      </button>
    </form>
  )
}
