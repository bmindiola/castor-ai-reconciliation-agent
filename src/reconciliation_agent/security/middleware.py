"""FastAPI middleware for input validation and prompt injection detection."""

import logging
import json

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from ..config.settings import Settings
from ..security.patterns import detect_injection

logger = logging.getLogger(__name__)


class PromptInjectionMiddleware(BaseHTTPMiddleware):
    """Intercepts requests and validates input for prompt injection attempts."""

    def __init__(self, app, settings: Settings) -> None:
        super().__init__(app)
        self._max_length = settings.max_prompt_length

    async def dispatch(self, request: Request, call_next):
        # Only check POST requests to query endpoints
        if request.method == "POST" and "/query" in request.url.path:
            body = await request.body()

            try:
                data = json.loads(body)
            except (json.JSONDecodeError, UnicodeDecodeError):
                return JSONResponse(
                    status_code=400,
                    content={"detail": "Invalid JSON in request body"},
                )

            prompt = data.get("prompt", "")

            # Length check
            if len(prompt) > self._max_length:
                logger.warning("Prompt too long: %d chars (max %d)", len(prompt), self._max_length)
                return JSONResponse(
                    status_code=400,
                    content={
                        "detail": f"Prompt exceeds maximum length of {self._max_length} characters"
                    },
                )

            # Injection check
            is_injection, description = detect_injection(prompt)
            if is_injection:
                logger.warning("Prompt injection blocked: %s", description)
                return JSONResponse(
                    status_code=400,
                    content={"detail": "Request blocked: potentially unsafe input detected"},
                )

        return await call_next(request)
