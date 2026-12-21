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
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

    # Refresh token lifetime in days.
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    # Directory that holds global and store-scoped Markdown knowledge files.
    KNOWLEDGE_DIR: str = os.getenv("KNOWLEDGE_DIR", "/app/knowledge")

    # Embedding provider: "gemini" for real vectors, "fake" for offline/dev checks.
    EMBEDDING_PROVIDER: str = os.getenv("EMBEDDING_PROVIDER", "gemini")

    # Gemini embedding model identifier used by LangChain.
    GEMINI_EMBEDDING_MODEL: str = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2")

    # Output vector size stored in PostgreSQL (must match the embedding model).
    GEMINI_EMBEDDING_DIMENSIONS: int = int(os.getenv("GEMINI_EMBEDDING_DIMENSIONS", "768"))

    # PostgreSQL table used by langchain-postgres PGVectorStore.
    KNOWLEDGE_VECTOR_TABLE: str = os.getenv("KNOWLEDGE_VECTOR_TABLE", "knowledge_chunks")

    # Optional slug->id map such as "demo-store:1,other-store:2".
    KNOWLEDGE_STORE_SLUG_MAP: str = os.getenv("KNOWLEDGE_STORE_SLUG_MAP", "")

    # Gemini chat model used for grounded RAG answers.
    GEMINI_CHAT_MODEL: str = os.getenv("GEMINI_CHAT_MODEL", "gemini-3.8-flash")

    # Maximum cosine distance accepted from pgvector (lower is closer).
    RAG_MAX_DISTANCE: float = float(os.getenv("RAG_MAX_DISTANCE", "1.25"))

    # Default number of chunks to retrieve for /ai/ask.
    RAG_DEFAULT_TOP_K: int = int(os.getenv("RAG_DEFAULT_TOP_K", "5"))


# Create settings instance
settings = Settings()
