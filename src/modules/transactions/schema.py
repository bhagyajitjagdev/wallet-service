from datetime import datetime
from decimal import Decimal

from sqlmodel import SQLModel

from src.models import TransactionType, TransactionStatus


class TransactionCreate(SQLModel):
    idempotency_key: str
    type: TransactionType
    user_id: int
    asset_id: int
    amount: Decimal
    description: str | None = None


class TransactionResponse(SQLModel):
    id: int
    idempotency_key: str
    type: TransactionType
    user_id: int
    asset_id: int
    amount: Decimal
    status: TransactionStatus
    description: str | None
    created_at: datetime
