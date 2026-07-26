from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime, timezone

class AuditRequest(BaseModel):
    url: HttpUrl


from pydantic import BaseModel
from typing import Optional


class AuditResponse(BaseModel):
    url: str
    status_code: int
    response_time_ms: float
    final_url: str
    title: Optional[str]
    meta_description: Optional[str]
    content_length: int
    content_type: str
    server : str
    encoding : str
    timestamp : datetime = Field( default_factory=lambda: datetime.now(timezone.utc))
    redirected: int