import logging
import sys
from contextvars import ContextVar

import structlog

request_id_ctx = ContextVar("request_id", default="-")


def add_request_id(_, __, event_dict):
    event_dict["request_id"] = request_id_ctx.get()
    return event_dict


logging.basicConfig(
    format="%(message)s",
    stream=sys.stdout,
    level=logging.INFO,
)

structlog.configure(
    processors=[
        add_request_id,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ],
    logger_factory=structlog.stdlib.LoggerFactory(),
)

logger = structlog.get_logger()