from fastapi import APIRouter, HTTPException
from sqlmodel import select

from src.db import get_session
from src.models import User
from src.modules.users.schema import UserCreate, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse, status_code=201)
async def create_user(data: UserCreate):
    async with get_session() as session:
        user = User(**data.model_dump())
        session.add(user)
        await session.flush()
        await session.refresh(user)
        return user


@router.get("/", response_model=list[UserResponse])
async def get_all_users():
    async with get_session() as session:
        result = await session.exec(select(User))
        return result.all()


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    async with get_session() as session:
        user = await session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
