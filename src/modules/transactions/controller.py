from decimal import Decimal

from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db import get_session
from src.models import (
    EntryType,
    Ledger,
    Transaction,
    TransactionStatus,
    TransactionType,
    Wallet,
)
from src.modules.transactions.schema import TransactionCreate, TransactionResponse

router = APIRouter(prefix="/transactions", tags=["Transactions"])

# Treasury user IDs — system accounts (1 to 10)
TREASURY_COUNT = 10


def get_treasury_id(user_id: int) -> int:
    return (user_id % TREASURY_COUNT) + 1


async def get_or_create_wallet(
    session: AsyncSession, user_id: int, asset_id: int
) -> Wallet:
    """Get existing wallet or create one with zero balance. Locks the row for update."""
    result = await session.exec(
        select(Wallet)
        .where(Wallet.user_id == user_id, Wallet.asset_id == asset_id)
        .with_for_update()
    )
    wallet = result.first()
    if not wallet:
        wallet = Wallet(user_id=user_id, asset_id=asset_id, balance=Decimal("0"))
        session.add(wallet)
        await session.flush()
    return wallet


@router.post("/", response_model=TransactionResponse, status_code=201)
async def create_transaction(data: TransactionCreate):
    if data.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    try:
        async with get_session() as session:
            # Idempotency check
            result = await session.exec(
                select(Transaction).where(
                    Transaction.idempotency_key == data.idempotency_key
                )
            )
            existing = result.first()
            if existing:
                return existing

            # Lock wallets in consistent order to avoid deadlocks
            user_id = data.user_id
            treasury_id = get_treasury_id(user_id)

            first_id, second_id = sorted([user_id, treasury_id])

            first_wallet = await get_or_create_wallet(session, first_id, data.asset_id)
            second_wallet = await get_or_create_wallet(
                session, second_id, data.asset_id
            )

            if first_id == user_id:
                user_wallet, treasury_wallet = first_wallet, second_wallet
            else:
                user_wallet, treasury_wallet = second_wallet, first_wallet

            # Determine debit/credit direction
            if data.type in (TransactionType.TOP_UP, TransactionType.BONUS):
                debit_wallet = treasury_wallet
                credit_wallet = user_wallet
            elif data.type == TransactionType.SPEND:
                debit_wallet = user_wallet
                credit_wallet = treasury_wallet
            else:
                raise HTTPException(status_code=400, detail="Invalid transaction type")

            # Check sufficient balance for debit wallet
            if debit_wallet.balance < data.amount:
                raise HTTPException(status_code=400, detail="Insufficient balance")

            # Create transaction record
            transaction = Transaction(
                idempotency_key=data.idempotency_key,
                type=data.type,
                user_id=data.user_id,
                asset_id=data.asset_id,
                amount=data.amount,
                status=TransactionStatus.PENDING,
                description=data.description,
            )
            session.add(transaction)
            await session.flush()

            # Update balances
            debit_wallet.balance -= data.amount
            credit_wallet.balance += data.amount

            # Create ledger entries
            debit_entry = Ledger(
                transaction_id=transaction.id,
                wallet_id=debit_wallet.id,
                entry_type=EntryType.DEBIT,
                amount=data.amount,
                balance=debit_wallet.balance,
            )
            credit_entry = Ledger(
                transaction_id=transaction.id,
                wallet_id=credit_wallet.id,
                entry_type=EntryType.CREDIT,
                amount=data.amount,
                balance=credit_wallet.balance,
            )
            session.add(debit_entry)
            session.add(credit_entry)

            # Mark completed
            transaction.status = TransactionStatus.COMPLETED
            await session.flush()
            await session.refresh(transaction)

            return transaction

    except IntegrityError:
        # Race condition: another request with the same idempotency key
        # committed between SELECT and INSERT. Return the existing one.
        async with get_session() as session:
            result = await session.exec(
                select(Transaction).where(
                    Transaction.idempotency_key == data.idempotency_key
                )
            )
            return result.first()


@router.get("/", response_model=list[TransactionResponse])
async def get_transactions(user_id: int | None = None):
    async with get_session() as session:
        query = select(Transaction)
        if user_id is not None:
            query = query.where(Transaction.user_id == user_id)
        result = await session.exec(query)
        return result.all()


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(transaction_id: int):
    async with get_session() as session:
        transaction = await session.get(Transaction, transaction_id)
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        return transaction
