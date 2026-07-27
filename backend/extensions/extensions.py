from redis.asyncio import Redis
from slowapi import Limiter
from slowapi.util import get_remote_address
import os
from dotenv import load_dotenv
load_dotenv()


if os.getenv('ENV')== "production":
    limiter = Limiter(key_func=get_remote_address, storage_uri=os.getenv("REDIS_URL"))

else:
    limiter = Limiter(key_func=get_remote_address)
