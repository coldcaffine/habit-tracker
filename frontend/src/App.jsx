import { useEffect, useState } from 'react'
import { api } from './api'
import AuthForm from './AuthForm.jsx'
import Dashboard from './Dashboard.jsx'

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem('token'))
  const [user, setUser] = useState(null)

  useEffect(() => {
    const savedUser = localStorage.getItem('user')
    if (savedUser) setUser(JSON.parse(savedUser))
  }, [])

  function handleAuthSuccess({ access_token, user }) {
    localStorage.setItem('token', access_token)
    localStorage.setItem('user', JSON.stringify(user))
    setToken(access_token)
    setUser(user)
  }

  function handleLogout() {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setToken(null)
    setUser(null)
  }

  return (
    <div style={{ maxWidth: 640, margin: '40px auto', fontFamily: 'system-ui, sans-serif', padding: '0 16px' }}>
      <h1>Habit Tracker</h1>
      {token && user ? (
        <Dashboard token={token} user={user} onLogout={handleLogout} />
      ) : (
        <AuthForm onSuccess={handleAuthSuccess} />
      )}
    </div>
  )
}
