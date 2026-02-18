from datetime import datetime
from decimal import Decimal

from sqlmodel import SQLModel


class WalletResponse(SQLModel):
    id: int
    user_id: int
    asset_id: int
    balance: Decimal
    created_at: datetime
