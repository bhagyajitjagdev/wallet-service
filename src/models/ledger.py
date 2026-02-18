import enum
from datetime import datetime
from decimal import Decimal

from sqlmodel import Column, DateTime, Field, SQLModel

from src.utils import utc_now


class EntryType(str, enum.Enum):
    CREDIT = "credit"  # money in
    DEBIT = "debit"  # money out


class Ledger(SQLModel, table=True):
    __tablename__ = "ledger"

    id: int | None = Field(default=None, primary_key=True)
    transaction_id: int = Field(foreign_key="transactions.id", index=True)
    wallet_id: int = Field(foreign_key="wallets.id", index=True)
    entry_type: EntryType
    amount: Decimal = Field(max_digits=18, decimal_places=4)
    balance: Decimal = Field(max_digits=18, decimal_places=4)
    created_at: datetime = Field(
        default_factory=utc_now,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
