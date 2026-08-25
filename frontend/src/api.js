const BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

async function request(path, { method = 'GET', body, token } = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  })

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    const message =
      typeof data.detail === 'string'
        ? data.detail
        : Array.isArray(data.detail)
          ? data.detail.map((d) => d.msg).join(', ')
          : 'Something went wrong'
    throw new Error(message)
  }

  if (res.status === 204) return null
  return res.json()
}

export const api = {
  register: (payload) => request('/register', { method: 'POST', body: payload }),
  login: (payload) => request('/login', { method: 'POST', body: payload }),
  listHabits: (token) => request('/habits', { token }),
  createHabit: (name, token) => request('/habits', { method: 'POST', body: { name }, token }),
  checkIn: (habitId, local_date, token) =>
    request(`/habits/${habitId}/checkins`, {
      method: 'POST',
      body: local_date ? { local_date } : {},
      token,
    }),
}
