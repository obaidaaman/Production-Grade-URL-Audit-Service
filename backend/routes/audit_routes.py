from fastapi import APIRouter, Request, Response
from models.models import AuditRequest
from controllers.audit_controller import audit_url
from extensions.extensions import limiter


router = APIRouter()


@router.post("/audit")
@limiter.limit("10/minute")
async def audit(body: AuditRequest, request: Request, res: Response):
    return await audit_url(body, request)