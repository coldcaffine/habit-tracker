import { useEffect, useState } from 'react'
import { api } from './api'

export default function Dashboard({ token, user, onLogout }) {
  const [habits, setHabits] = useState([])
  const [newHabitName, setNewHabitName] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  async function refresh() {
    setLoading(true)
    try {
      const data = await api.listHabits(token)
      setHabits(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  async function handleAddHabit(e) {
    e.preventDefault()
    setError('')
    try {
      await api.createHabit(newHabitName, token)
      setNewHabitName('')
      refresh()
    } catch (err) {
      setError(err.message)
    }
  }

  async function handleCheckIn(habitId, localDate) {
    setError('')
    try {
      await api.checkIn(habitId, localDate, token)
      refresh()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ color: '#666', fontSize: 13 }}>
          {user.email} — {user.timezone}
        </div>
        <button onClick={onLogout}>Log out</button>
      </div>

      <form onSubmit={handleAddHabit} style={{ display: 'flex', gap: 8, margin: '20px 0' }}>
        <input
          placeholder="New habit name"
          value={newHabitName}
          onChange={(e) => setNewHabitName(e.target.value)}
          required
        />
        <button type="submit">Add habit</button>
      </form>

      {error && <div style={{ color: 'crimson', marginBottom: 12 }}>{error}</div>}
      {loading ? (
        <div>Loading...</div>
      ) : habits.length === 0 ? (
        <div style={{ color: '#666' }}>No habits yet — add one above.</div>
      ) : (
        habits.map((habit) => (
          <HabitCard key={habit.id} habit={habit} onCheckIn={handleCheckIn} />
        ))
      )}
    </div>
  )
}

function HabitCard({ habit, onCheckIn }) {
  const [backfillDate, setBackfillDate] = useState('')
  const checkedInDates = new Set(habit.checkins.map((c) => c.local_date))
  const todayLocal = new Date().toISOString().slice(0, 10) // display only; server validates the real local day

  return (
    <div style={{ border: '1px solid #ddd', borderRadius: 8, padding: 14, marginBottom: 12 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        <strong>{habit.name}</strong>
        <span style={{ fontSize: 13, color: '#666' }}>
          🔥 {habit.current_streak} current · {habit.longest_streak} longest
        </span>
      </div>

      <div style={{ display: 'flex', gap: 8, marginTop: 10, alignItems: 'center' }}>
        <button onClick={() => onCheckIn(habit.id, null)}>Check in today</button>
        <input
          type="date"
          value={backfillDate}
          max={todayLocal}
          onChange={(e) => setBackfillDate(e.target.value)}
        />
        <button
          disabled={!backfillDate}
          onClick={() => {
            onCheckIn(habit.id, backfillDate)
            setBackfillDate('')
          }}
        >
          Backfill
        </button>
      </div>

      <div style={{ fontSize: 12, color: '#999', marginTop: 8 }}>
        {habit.checkins.length} check-in{habit.checkins.length === 1 ? '' : 's'} logged
      </div>
    </div>
  )
}
