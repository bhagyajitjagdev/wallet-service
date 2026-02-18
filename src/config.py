from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://wallet_user:wallet_pass@localhost:5432/wallet_db"

    model_config = {"env_file": ".env"}


settings = Settings()
