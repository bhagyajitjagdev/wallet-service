from datetime import datetime

from sqlmodel import SQLModel


class AssetCreate(SQLModel):
    name: str
    description: str | None = None


class AssetResponse(SQLModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
