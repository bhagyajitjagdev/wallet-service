from fastapi import APIRouter

from src.modules.assets import router as assets_router
from src.modules.users import router as users_router
from src.modules.wallets import router as wallets_router
from src.modules.transactions import router as transactions_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(assets_router)
api_router.include_router(users_router)
api_router.include_router(wallets_router)
api_router.include_router(transactions_router)
