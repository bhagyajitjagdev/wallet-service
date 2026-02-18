# Wallet Service

## Setup

```bash
docker compose up --build
```

This starts PostgreSQL, runs migrations, and launches the API at `http://localhost:8000`.

Seed the database:

```bash
docker compose exec app uv run python -m scripts.seed
```

API docs available at `http://localhost:8000/docs`.

## Technology Choices

- **Python + FastAPI** — async support out of the box, fast to build and easy to read. Auto generates API docs at `/docs`.
- **PostgreSQL** — reliable, supports row-level locking and ACID transactions which we need for safe money handling.
- **SQLModel + Alembic** — clean ORM with migration support.
- **AsyncPG** — async PostgreSQL driver with connection pooling for handling many requests at once.

## Concurrency Strategy

Every transaction (top-up, bonus, spend) locks the involved wallet rows before making changes. This means if two requests try to update the same wallet at the same time, one waits for the other to finish first — so balances never go out of sync.

To avoid deadlocks (where two requests wait on each other forever), we always lock wallets in the same order (sorted by user ID). This way one request always goes first and the other waits — no circular waiting.

To reduce bottlenecks, the treasury (system account) is split into 10 shards. Each user is assigned to a specific treasury shard, so not everyone is fighting over the same row.

For idempotency, each transaction carries a unique key from the client. If the same key is sent twice, the second request just returns the first result without processing again.
