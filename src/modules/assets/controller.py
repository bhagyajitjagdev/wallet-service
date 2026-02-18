from fastapi import APIRouter, HTTPException
from sqlmodel import select

from src.db import get_session
from src.models import Asset
from src.modules.assets.schema import AssetCreate, AssetResponse

router = APIRouter(prefix="/assets", tags=["Assets"])


@router.post("/", response_model=AssetResponse, status_code=201)
async def create_asset(data: AssetCreate):
    async with get_session() as session:
        asset = Asset(**data.model_dump())
        session.add(asset)
        await session.flush()
        await session.refresh(asset)
        return asset


@router.get("/", response_model=list[AssetResponse])
async def get_all_assets():
    async with get_session() as session:
        result = await session.exec(select(Asset))
        return result.all()


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(asset_id: int):
    async with get_session() as session:
        asset = await session.get(Asset, asset_id)
        if not asset:
            raise HTTPException(status_code=404, detail="Asset not found")
        return asset
