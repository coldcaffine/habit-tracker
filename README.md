# Habit Tracker

A fullstack habit tracker with timezone-aware streaks.

## Stack
- **Backend**: FastAPI + SQLAlchemy, SQLite by default (set `DATABASE_URL` to point at Postgres instead — no code changes needed)
- **Frontend**: React (Vite)
- **Auth**: JWT (python-jose) + bcrypt password hashing (passlib)

## Where the local-day logic lives
All timezone/local-day logic is isolated in `backend/app/timezone_utils.py`:
- `today_in_timezone(tz_name)` — resolves "today" for a user, using Python's
  stdlib `zoneinfo` against their stored IANA timezone.
- `is_future_local_date(target_date, tz_name)` — used to reject future-dated check-ins.

Nothing else in the codebase computes a date from a raw UTC timestamp. When a
check-in is created (`main.py::create_checkin`), the server resolves the
correct local date *once*, at write time, and stores it as a plain `DATE`
column (`CheckIn.local_date`) — never a timestamp that would need
re-interpreting later. A unique constraint on `(habit_id, local_date)` is the
DB-level backstop against duplicate check-ins.

Streak calculation (`backend/app/streaks.py`) is pure functions over a sorted
list of dates — no DB or clock dependency, so it's directly unit tested in
`backend/tests/test_streaks.py`.

## Setup

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API docs available at `http://localhost:8000/docs`.

Optional: point at Postgres instead of the default SQLite file:
```bash
export DATABASE_URL="postgresql://user:pass@host:port/dbname"
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Runs at `http://localhost:5173`. Set `VITE_API_URL` if the backend isn't on
`localhost:8000`.

### Tests
```bash
cd backend
pip install pytest
pytest tests/
```

## Key decisions
- **SQLite over Postgres for the default setup** — trades nothing in terms of
  correctness for this scope, and lets a reviewer clone + run with zero
  external dependencies. `DATABASE_URL` swaps it to Postgres in one line.
- **Streak logic kept database-agnostic** — pulling all check-in dates and
  computing streaks in Python (rather than in SQL) keeps the logic testable
  and readable; habit check-in volume is small enough that this isn't a
  performance concern.
- **"Current streak" counts a streak as alive through yesterday** — if you
  checked in every day through yesterday but haven't checked in yet today,
  the streak isn't reset to 0 until a full day is missed.
- **Duplicate/future-date validation happens at both the API and DB layer** —
  the API rejects future dates and returns a clear 422; the DB's unique
  constraint on `(habit_id, local_date)` is the backstop for duplicates,
  surfaced as a 409.
