"""FastAPI application factory with lifespan management."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .agent.graph import build_graph
from .api.error_handlers import register_error_handlers
from .api.router import router
from .config.settings import get_settings
from .security.middleware import PromptInjectionMiddleware

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Application lifespan: initialize resources on startup, cleanup on shutdown."""
    settings = get_settings()

    # Configure logging
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    logger.info("Starting Reconciliation Agent (env=%s)", settings.app_env)

    # Build agent graph
    application.state.graph = build_graph(settings)  # type: ignore[attr-defined]
    application.state.settings = settings  # type: ignore[attr-defined]

    logger.info("Agent graph initialized successfully")
    logger.info("Swagger UI: http://localhost:%d/docs", settings.api_port)
    logger.info("ReDoc:      http://localhost:%d/redoc", settings.api_port)
    yield

    logger.info("Shutting down Reconciliation Agent")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    fastapi_app = FastAPI(
        title="Castor AI Reconciliation Agent",
        description="AI-powered reconciliation agent for logistics invoice matching",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Middleware
    fastapi_app.add_middleware(
        CORSMiddleware,  # type: ignore[arg-type]
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    fastapi_app.add_middleware(PromptInjectionMiddleware, settings=settings)  # type: ignore[arg-type]

    # Error handlers
    register_error_handlers(fastapi_app)

    # Routes
    fastapi_app.include_router(router)

    return fastapi_app


app = create_app()
