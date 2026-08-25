from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator

from app.timezone_utils import validate_timezone


class UserRegister(BaseModel):
    email: EmailStr
    password: str
    timezone: str

    @field_validator("timezone")
    @classmethod
    def check_timezone(cls, v: str) -> str:
        try:
            validate_timezone(v)
        except ValueError as e:
            raise ValueError(str(e))
        return v

    @field_validator("password")
    @classmethod
    def check_password_len(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    timezone: str

    class Config:
        from_attributes = True


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class HabitCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def check_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Habit name cannot be empty")
        if len(v) > 100:
            raise ValueError("Habit name must be 100 characters or fewer")
        return v


class HabitOut(BaseModel):
    id: int
    name: str
    created_at: datetime

    class Config:
        from_attributes = True


class CheckInCreate(BaseModel):
    # Omit to default to "today" in the user's local timezone.
    local_date: Optional[date] = None


class CheckInOut(BaseModel):
    id: int
    local_date: date
    created_at: datetime

    class Config:
        from_attributes = True


class HabitWithStreaks(BaseModel):
    id: int
    name: str
    created_at: datetime
    current_streak: int
    longest_streak: int
    checkins: list[CheckInOut]

    class Config:
        from_attributes = True
