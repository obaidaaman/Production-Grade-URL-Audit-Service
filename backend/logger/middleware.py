import uuid

from starlette.middleware.base import BaseHTTPMiddleware

from logger.config import logger, request_id_ctx


class RequestIDMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):

        request_id = request.headers.get(
            "X-Request-ID",
            str(uuid.uuid4()),
        )

        token = request_id_ctx.set(request_id)

        logger.info(
            "request_started",
            method=request.method,
            path=request.url.path,
            client_ip=request.client.host,
        )

        try:
            response = await call_next(request)

            logger.info(
                "request_completed",
                status=response.status_code,
            )

            response.headers["X-Request-ID"] = request_id

            return response

        finally:
            request_id_ctx.reset(token)