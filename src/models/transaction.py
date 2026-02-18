import enum
from datetime import datetime
from decimal import Decimal

from sqlmodel import Column, DateTime, Field, SQLModel

from src.utils import utc_now


class TransactionType(str, enum.Enum):
    TOP_UP = "top_up"
    BONUS = "bonus"
    SPEND = "spend"


class TransactionStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class Transaction(SQLModel, table=True):
    __tablename__ = "transactions"

    id: int | None = Field(default=None, primary_key=True)
    idempotency_key: str = Field(unique=True, index=True)
    type: TransactionType
    user_id: int = Field(foreign_key="users.id", index=True)
    asset_id: int = Field(foreign_key="assets.id")
    amount: Decimal = Field(max_digits=18, decimal_places=4)
    status: TransactionStatus = Field(default=TransactionStatus.PENDING)
    description: str | None = None
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
