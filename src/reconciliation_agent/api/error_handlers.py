"""Custom exception classes and FastAPI error handlers."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class LLMTimeoutError(Exception):
    """LLM provider timed out."""


class ERPConnectionError(Exception):
    """Cannot connect to ERP system."""


class PromptInjectionError(Exception):
    """Prompt injection detected."""


class RateLimitError(Exception):
    """Rate limit exceeded."""


def register_error_handlers(app: FastAPI) -> None:
    """Register custom exception handlers on the FastAPI app."""

    @app.exception_handler(LLMTimeoutError)
    async def llm_timeout_handler(_request: Request, exc: LLMTimeoutError):
        logger.error("LLM timeout: %s", exc)
        return JSONResponse(
            status_code=504,
            content={"detail": "LLM service timed out. Please try again.", "error_code": "LLM_TIMEOUT"},
        )

    @app.exception_handler(ERPConnectionError)
    async def erp_connection_handler(_request: Request, exc: ERPConnectionError):
        logger.error("ERP connection error: %s", exc)
        return JSONResponse(
            status_code=503,
            content={"detail": "ERP system unavailable. Please try again later.", "error_code": "ERP_UNAVAILABLE"},
        )

    @app.exception_handler(PromptInjectionError)
    async def injection_handler(_request: Request, exc: PromptInjectionError):
        logger.warning("Prompt injection: %s", exc)
        return JSONResponse(
            status_code=400,
            content={"detail": "Request blocked: potentially unsafe input detected", "error_code": "PROMPT_INJECTION"},
        )

    @app.exception_handler(RateLimitError)
    async def rate_limit_handler(_request: Request, _exc: RateLimitError):
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Please wait.", "error_code": "RATE_LIMIT"},
        )
