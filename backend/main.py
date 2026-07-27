from fastapi import FastAPI, Request
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from routes.audit_routes import router
from slowapi import Limiter
from contextlib import asynccontextmanager
from slowapi.util import get_remote_address
from redis.asyncio import Redis
import asyncio
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
import asyncio
import os
from extensions.extensions import limiter
from logger.middleware import RequestIDMiddleware
from dotenv import load_dotenv
load_dotenv()
@asynccontextmanager
async def lifespan(app:FastAPI):


    app.state.redis_client = Redis.from_url(os.environ["REDIS_URL"])
    app.state.audit_semaphore = asyncio.Semaphore(20)
   
    try:
        yield
    finally:
       await app.state.redis_client.aclose()

app = FastAPI(debug=True, lifespan=lifespan)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        os.getenv("FRONTEND_URL"),
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter

app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(router)
app.add_middleware(RequestIDMiddleware)


@app.get("/", status_code=200)
@limiter.limit("10/minute")
async def health(request:Request):
    
    return {
        "status": "healthy"
    }

if __name__ == "__main__":
    uvicorn.run(app,access_log=False)
