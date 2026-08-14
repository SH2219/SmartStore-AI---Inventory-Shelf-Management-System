"""
Configuration module for SmartShelf application settings.
"""

import os

from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Settings:
    """
    Application settings loaded from environment variables.
    """

    # Database connection string
    DATABASE_URL: str = os.getenv("DATABASE_URL")

    # Redis host (localhost or container name)
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")

    # Redis port (default 6379)
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))

    # Secret key used to sign bearer tokens.
    SECRET_KEY: str = os.getenv("SECRET_KEY", "smartstore-dev-secret-key")

    # Access token lifetime in minutes.
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )

    # Refresh token lifetime in days.
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))


# Create settings instance
settings = Settings()
