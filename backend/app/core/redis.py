
import redis
from app.core.config import settings


"""
This file initializes Redis client.

Redis is used for:
- Caching
- Fast data retrieval
- Reducing DB load
"""

# Create Redis client
redis_client = redis.Redis(
    host=settings.REDIS_HOST,  # usually localhost
    port=settings.REDIS_PORT,  # default 6379
    decode_responses=True      # auto convert bytes → string
)