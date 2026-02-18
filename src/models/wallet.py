from datetime import datetime
from decimal import Decimal

from sqlmodel import Column, DateTime, Field, SQLModel, UniqueConstraint

from src.utils import utc_now


class Wallet(SQLModel, table=True):
    __tablename__ = "wallets"
    __table_args__ = (UniqueConstraint("user_id", "asset_id"),)

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    asset_id: int = Field(foreign_key="assets.id", index=True)
    balance: Decimal = Field(default=Decimal("0"), max_digits=18, decimal_places=4)
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
