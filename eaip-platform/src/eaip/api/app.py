"""FastAPI application factory and ASGI entrypoint for EAIP."""

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager
from typing import cast

from fastapi import APIRouter, FastAPI, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from eaip.application.bootstrap import build_platform
from eaip.health.checks import HealthStatus
from eaip.lifecycle.phases import LifecyclePhase
from eaip.platform.platform import Platform


class PlatformStatusResponse(BaseModel):
    """Summary payload describing the running EAIP platform instance."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    version: str
    environment: str
    phase: str
    plugins: list[str] = Field(default_factory=list)
    capabilities: list[str] = Field(default_factory=list)
    feature_flags: list[str] = Field(default_factory=list)


class ServiceIndexResponse(BaseModel):
    """Metadata payload returned by the API root endpoint."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    service: str
    version: str
    docs: str
    endpoints: list[str]


def _resolve_cors_origins(cors_origins: Sequence[str] | None) -> list[str]:
    if cors_origins is not None:
        return list(cors_origins)
    raw = os.environ.get("EAIP_API_CORS_ORIGINS", "http://localhost:3000")
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def _get_platform(request: Request) -> Platform:
    return cast(Platform, request.app.state.platform)


def _build_router() -> APIRouter:
    router = APIRouter(prefix="/api")

    @router.get("", response_model=ServiceIndexResponse, tags=["meta"])
    @router.get("/", response_model=ServiceIndexResponse, include_in_schema=False)
    async def api_index(request: Request) -> ServiceIndexResponse:
        """Return service metadata and available API endpoints."""
        active = _get_platform(request)
        return ServiceIndexResponse(
            service=active.name,
            version=active.version,
            docs="/api/docs",
            endpoints=["/api/health", "/api/platform"],
        )

    @router.get("/health", tags=["health"])
    async def health_check(request: Request, response: Response) -> dict[str, object]:
        """Run all registered platform health checks and return the rollup report."""
        active = _get_platform(request)
        report = await active.health.report()
        if report.status is HealthStatus.UNHEALTHY:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return report.model_dump(mode="json")

    @router.get("/platform", response_model=PlatformStatusResponse, tags=["platform"])
    async def platform_status(request: Request) -> PlatformStatusResponse:
        """Return runtime status, registered plugins, capabilities, and flags."""
        active = _get_platform(request)
        return PlatformStatusResponse(
            name=active.name,
            version=active.version,
            environment=str(active.settings.core.environment),
            phase=str(active.phase),
            plugins=[plugin.manifest.name for plugin in active.plugins.all()],
            capabilities=[capability.name for capability in active.capabilities.all()],
            feature_flags=active.feature_flags.known(),
        )

    return router


def create_app(
    platform: Platform | None = None,
    *,
    cors_origins: Sequence[str] | None = None,
) -> FastAPI:
    """Create and configure the EAIP FastAPI application.

    Args:
        platform: Optional pre-built :class:`Platform` instance. When omitted,
            ``build_platform()`` is invoked during ASGI lifespan startup.
        cors_origins: Optional explicit list of allowed CORS origins. Defaults
            to ``EAIP_API_CORS_ORIGINS`` or ``["http://localhost:3000"]``.

    Returns:
        Configured :class:`FastAPI` ASGI application.
    """

    @asynccontextmanager
    async def lifespan(fastapi_app: FastAPI) -> AsyncIterator[None]:
        active = platform if platform is not None else build_platform()
        started_by_app = active.phase is not LifecyclePhase.RUNNING
        if started_by_app:
            await active.start()
        fastapi_app.state.platform = active
        try:
            yield
        finally:
            if started_by_app and active.phase is LifecyclePhase.RUNNING:
                await active.stop()

    fastapi_app = FastAPI(
        title="EAIP Platform API",
        description="HTTP API for the Enterprise Autonomous Intelligence Platform.",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    origins = _resolve_cors_origins(cors_origins)
    if origins:
        fastapi_app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    fastapi_app.include_router(_build_router())
    return fastapi_app


app = create_app()
