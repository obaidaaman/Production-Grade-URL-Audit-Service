from fastapi import FastAPI, Request
import uvicorn
from routes.audit_routes import router
from slowapi import Limiter
from contextlib import asynccontextmanager
from slowapi.util import get_remote_address
from redis.asyncio import Redis
import asyncio
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
import asyncio
from extensions.extensions import limiter
@asynccontextmanager
async def lifespan(app:FastAPI):


    app.state.redis_client = Redis()
    app.state.audit_semaphore = asyncio.Semaphore(20)
   
    try:
        yield
    finally:
       await app.state.redis_client.aclose()

app = FastAPI(debug=True, lifespan=lifespan)


app.state.limiter = limiter

app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(router)


@app.get("/", status_code=200)
@limiter.limit("10/minute")
async def health(request:Request):
    await asyncio.sleep(2)
    return {
        "status": "healthy"
    }

if __name__ == "__main__":
    uvicorn.run(app)
