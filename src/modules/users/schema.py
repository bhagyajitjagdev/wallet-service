from datetime import datetime

from sqlmodel import SQLModel


class UserCreate(SQLModel):
    name: str
    email: str | None = None
    is_system: bool = False


class UserResponse(SQLModel):
    id: int
    name: str
    email: str | None
    is_system: bool
    created_at: datetime
