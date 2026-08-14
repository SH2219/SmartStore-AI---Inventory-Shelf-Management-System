import redis

from app.core.config import settings

"""
This file initializes the shared Redis client.

Redis is used for:
- caching
- faster repeated reads
- reducing database load
"""


redis_client = redis.Redis(
    host=settings.REDIS_HOST,  # Usually localhost in local development.
    port=settings.REDIS_PORT,  # Default Redis port.
    decode_responses=True,  # Return strings instead of raw bytes.
)
