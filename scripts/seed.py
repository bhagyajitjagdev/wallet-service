import asyncio
from decimal import Decimal

from sqlmodel import select

from src.db import get_session
from src.models import Asset, User, Wallet, Transaction, Ledger, EntryType, TransactionType, TransactionStatus


ASSET_TYPES = [
    {"name": "Gold Coins", "description": "Gold Coins"},
    {"name": "Diamonds", "description": "Diamonds"},
    {"name": "Loyalty Points", "description": "Loyalty Points"},
]

TREASURY_COUNT = 10

SEED_USERS = [
    {"name": "Bhagyajit", "email": "bhagyajit@gmail.com"},
    {"name": "Ankit", "email": "ankit@gmail.com"},
    {"name": "Sanjay", "email": "sanjay@gmail.com"},
]

# Initial balances for seeded users (per asset type)
INITIAL_BALANCES = {
    "Gold Coins": Decimal("1000"),
    "Diamonds": Decimal("500"),
    "Loyalty Points": Decimal("2000"),
}


async def seed():
    async with get_session() as session:
        # Check if already seeded
        result = await session.exec(select(Asset))
        if result.first():
            print("Database already seeded. Skipping.")
            return

    # 1. Create asset types
    assets = {}
    async with get_session() as session:
        for asset_data in ASSET_TYPES:
            asset = Asset(**asset_data)
            session.add(asset)
        await session.flush()

        result = await session.exec(select(Asset))
        for a in result.all():
            assets[a.name] = a
            print(f"Created asset: {a.name} (id={a.id})")

    # 2. Create treasury users (IDs 1-10)
    async with get_session() as session:
        for i in range(1, TREASURY_COUNT + 1):
            treasury = User(name=f"Treasury-{i}", is_system=True)
            session.add(treasury)
        await session.flush()
        print(f"Created {TREASURY_COUNT} treasury accounts (IDs 1-{TREASURY_COUNT})")

    # 3. Create treasury wallets (10 treasuries x 3 assets = 30 wallets)
    async with get_session() as session:
        for i in range(1, TREASURY_COUNT + 1):
            for asset_name, asset in assets.items():
                wallet = Wallet(
                    user_id=i,
                    asset_id=asset.id,
                    balance=Decimal("1000000"),  # large initial treasury balance
                )
                session.add(wallet)
        await session.flush()
        print("Created treasury wallets with initial balance of 1,000,000 each")

    # 4. Create regular users
    users = []
    async with get_session() as session:
        for user_data in SEED_USERS:
            user = User(**user_data)
            session.add(user)
        await session.flush()

        result = await session.exec(
            select(User).where(User.is_system == False)
        )
        users = result.all()
        for u in users:
            print(f"Created user: {u.name} (id={u.id})")

    # 5. Create user wallets with initial balances + ledger entries
    async with get_session() as session:
        for user in users:
            for asset_name, asset in assets.items():
                initial_balance = INITIAL_BALANCES[asset_name]

                # Create user wallet
                user_wallet = Wallet(
                    user_id=user.id,
                    asset_id=asset.id,
                    balance=initial_balance,
                )
                session.add(user_wallet)
                await session.flush()

                # Pick treasury shard for this user
                treasury_id = (user.id % TREASURY_COUNT) + 1

                # Get treasury wallet
                result = await session.exec(
                    select(Wallet).where(
                        Wallet.user_id == treasury_id,
                        Wallet.asset_id == asset.id,
                    )
                )
                treasury_wallet = result.first()
                treasury_wallet.balance -= initial_balance

                # Create seed transaction
                transaction = Transaction(
                    idempotency_key=f"seed-{user.id}-{asset.id}",
                    type=TransactionType.BONUS,
                    user_id=user.id,
                    asset_id=asset.id,
                    amount=initial_balance,
                    status=TransactionStatus.COMPLETED,
                    description=f"Initial seed balance for {user.name} - {asset_name}",
                )
                session.add(transaction)
                await session.flush()

                # Create ledger entries
                debit_entry = Ledger(
                    transaction_id=transaction.id,
                    wallet_id=treasury_wallet.id,
                    entry_type=EntryType.DEBIT,
                    amount=initial_balance,
                    balance=treasury_wallet.balance,
                )
                credit_entry = Ledger(
                    transaction_id=transaction.id,
                    wallet_id=user_wallet.id,
                    entry_type=EntryType.CREDIT,
                    amount=initial_balance,
                    balance=user_wallet.balance,
                )
                session.add(debit_entry)
                session.add(credit_entry)

                print(f"  {user.name}: {initial_balance} {asset_name}")

    print("\nSeed completed successfully!")


if __name__ == "__main__":
    asyncio.run(seed())
