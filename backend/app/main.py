from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine, get_db
from app import models, schemas, auth
from app.timezone_utils import today_in_timezone, is_future_local_date
from app import streaks as streak_logic

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Habit Tracker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Auth ----------

@app.post("/register", response_model=schemas.TokenOut, status_code=status.HTTP_201_CREATED)
def register(payload: schemas.UserRegister, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = models.User(
        email=payload.email,
        password_hash=auth.hash_password(payload.password),
        timezone=payload.timezone,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = auth.create_access_token(user.id)
    return schemas.TokenOut(access_token=token, user=user)


@app.post("/login", response_model=schemas.TokenOut)
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not auth.verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = auth.create_access_token(user.id)
    return schemas.TokenOut(access_token=token, user=user)


# ---------- Habits ----------

@app.post("/habits", response_model=schemas.HabitOut, status_code=status.HTTP_201_CREATED)
def create_habit(
    payload: schemas.HabitCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    habit = models.Habit(user_id=current_user.id, name=payload.name)
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return habit


def _get_owned_habit(habit_id: int, user: models.User, db: Session) -> models.Habit:
    habit = db.query(models.Habit).filter(models.Habit.id == habit_id).first()
    if not habit or habit.user_id != user.id:
        # 404, not 403 — don't reveal that another user's habit exists
        raise HTTPException(status_code=404, detail="Habit not found")
    return habit


def _to_habit_with_streaks(habit: models.Habit, tz_name: str) -> schemas.HabitWithStreaks:
    dates = sorted(c.local_date for c in habit.checkins)
    today = today_in_timezone(tz_name)
    return schemas.HabitWithStreaks(
        id=habit.id,
        name=habit.name,
        created_at=habit.created_at,
        current_streak=streak_logic.current_streak(dates, today),
        longest_streak=streak_logic.longest_streak(dates),
        checkins=sorted(habit.checkins, key=lambda c: c.local_date),
    )


@app.get("/habits", response_model=list[schemas.HabitWithStreaks])
def list_habits(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    habits = db.query(models.Habit).filter(models.Habit.user_id == current_user.id).all()
    return [_to_habit_with_streaks(h, current_user.timezone) for h in habits]


@app.get("/habits/{habit_id}", response_model=schemas.HabitWithStreaks)
def get_habit(
    habit_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    habit = _get_owned_habit(habit_id, current_user, db)
    return _to_habit_with_streaks(habit, current_user.timezone)


# ---------- Check-ins ----------

@app.post(
    "/habits/{habit_id}/checkins",
    response_model=schemas.CheckInOut,
    status_code=status.HTTP_201_CREATED,
)
def create_checkin(
    habit_id: int,
    payload: schemas.CheckInCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    habit = _get_owned_habit(habit_id, current_user, db)

    target_date = payload.local_date or today_in_timezone(current_user.timezone)

    if is_future_local_date(target_date, current_user.timezone):
        raise HTTPException(
            status_code=422,
            detail="Cannot log a check-in for a future date (relative to your local timezone)",
        )

    checkin = models.CheckIn(habit_id=habit.id, local_date=target_date)
    db.add(checkin)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=f"Already checked in for {target_date.isoformat()}",
        )
    db.refresh(checkin)
    return checkin


@app.delete("/habits/{habit_id}/checkins/{checkin_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_checkin(
    habit_id: int,
    checkin_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    habit = _get_owned_habit(habit_id, current_user, db)
    checkin = db.query(models.CheckIn).filter(
        models.CheckIn.id == checkin_id, models.CheckIn.habit_id == habit.id
    ).first()
    if not checkin:
        raise HTTPException(status_code=404, detail="Check-in not found")
    db.delete(checkin)
    db.commit()
