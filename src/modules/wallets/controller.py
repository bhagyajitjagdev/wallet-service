from fastapi import APIRouter, HTTPException
from sqlmodel import select

from src.db import get_session
from src.models import Wallet
from src.modules.wallets.schema import WalletResponse

router = APIRouter(prefix="/users/{user_id}/wallets", tags=["Wallets"])


@router.get("/", response_model=list[WalletResponse])
async def get_user_wallets(user_id: int):
    async with get_session() as session:
        result = await session.exec(
            select(Wallet).where(Wallet.user_id == user_id)
        )
        return result.all()


@router.get("/{asset_id}", response_model=WalletResponse)
async def get_user_wallet(user_id: int, asset_id: int):
    async with get_session() as session:
        result = await session.exec(
            select(Wallet).where(
                Wallet.user_id == user_id, Wallet.asset_id == asset_id
            )
        )
        wallet = result.first()
        if not wallet:
            raise HTTPException(status_code=404, detail="Wallet not found")
        return wallet
