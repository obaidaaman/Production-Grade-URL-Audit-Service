"""
Shared test fixtures.

The app has a hard dependency on Redis in two places:
  1. extensions.py builds the rate limiter with storage_uri=REDIS_URL
  2. main.py's lifespan creates a real Redis() client for caching

Neither should require an actual Redis server to run the test suite.
- REDIS_URL is forced to "memory://" *before* the app is imported, so
  the rate limiter uses an in-process counter (the `limits` library's
  built-in memory backend) instead of trying to connect anywhere.
- The cache client is swapped for `fakeredis` right after the app's
  real startup/shutdown lifecycle has run, so no test ever touches a
  real Redis instance.
"""

import os

os.environ.setdefault("REDIS_URL", "memory://")
os.environ.setdefault("CACHE_TTL", "300")

import fakeredis.aioredis
import pytest
from fastapi.testclient import TestClient

from main import app
from extensions.extensions import limiter


@pytest.fixture
def client():
    with TestClient(app) as c:
        app.state.redis_client = fakeredis.aioredis.FakeRedis()
        yield c


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    """Give every test a clean rate-limit bucket so test order/count
    never causes an unrelated test to get a surprise 429."""
    limiter.reset()
    yield