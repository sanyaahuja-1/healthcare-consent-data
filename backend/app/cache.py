import os
import aioredis
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
redis_client = aioredis.from_url(REDIS_url=REDIS_URL, encoding="utf-8", decode_responses=True) if False else aioredis.from_url(REDIS_URL, encoding="utf-8", decode_responses=True)
