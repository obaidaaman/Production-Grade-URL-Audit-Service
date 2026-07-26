import time
from datetime import datetime, timezone
import httpx
from bs4 import BeautifulSoup
from fastapi  import HTTPException, Request
from models.models import AuditRequest, AuditResponse
import asyncio
import hashlib
from extensions.extensions import redis
import os
from dotenv import load_dotenv
load_dotenv()


async def audit_url(request: AuditRequest, req: Request):
    redis = req.app.state.redis_client

    url = str(request.url).rstrip("/")
    audit_semaphore = req.app.state.audit_semaphore
    cache_key = "audit:" + hashlib.sha256(url.encode("utf-8")).hexdigest()

   

    

   

    try:
        cache_data = await redis.get(cache_key)
        start = time.perf_counter()
        if cache_data:
            return AuditResponse.model_validate_json(cache_data)
        async with httpx.AsyncClient(
        timeout=10,
        follow_redirects=True
    ) as client:
            async with audit_semaphore:

            

                response = await client.get(str(request.url))
    except httpx.TimeoutException:
        raise HTTPException(detail="Request Timed out", status_code=504)
    
    except httpx.ConnectError:
         raise HTTPException(detail="Unable to connect on the target server",status_code=502)
    
    except httpx.HTTPError as e :
         raise HTTPException(detail=f"HTTP error occured: {str(e)}",status_code=502)
    
    except Exception:
        raise HTTPException(status_code=500,
                            detail="Something went wrong")
    
    
    
    


    end = time.perf_counter()

    soup = BeautifulSoup(response.text, "html.parser")

    title = None
    meta_description= None
    content_type = response.headers.get("content-type" ,"" )

    if "text/html" in content_type.lower():
         
        

         if soup.title and soup.title.string:
            title = soup.title.string.strip()

         tag = soup.find("meta", attrs={"name": "description"})

         if tag:
            meta_description = tag.get("content")

    audit_response = AuditResponse(
                url=str(request.url),
                status_code=response.status_code,
                response_time_ms=round((end - start) * 1000, 2),
                final_url=str(response.url),
                title=title,
                meta_description=meta_description,
                content_length=len(response.content),
                content_type=content_type,
                server=response.headers.get("server"),
                encoding=response.encoding,
                redirected=len(response.history) >0
            )
        
    
    await redis.set(cache_key, audit_response.model_dump_json(), ex=(os.getenv("CACHE_TTL")))


    return audit_response
   



   