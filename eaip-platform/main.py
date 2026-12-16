"""Vercel and ASGI entrypoint for the full EAIP platform HTTP service."""

from __future__ import annotations

import os
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

_SRC = Path(__file__).resolve().parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from fastapi import FastAPI  # noqa: E402

from eaip.__main__ import register_runtime_services  # noqa: E402
from eaip.app.builder import ApplicationBuilder  # noqa: E402
from eaip.http.api import create_app  # noqa: E402


def create_vercel_app() -> FastAPI:
    """Build the FastAPI ASGI app and wire runtime startup into its lifespan."""
    lifecycle = ApplicationBuilder().build()
    app = create_app(lifecycle)
    inner_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def lifespan(fastapi_app: FastAPI) -> AsyncIterator[None]:
        if not os.environ.get("EAIP_AUTH_SECRET") and os.environ.get("EAIP_AUTH__SECRET"):
            os.environ["EAIP_AUTH_SECRET"] = os.environ["EAIP_AUTH__SECRET"]
        await lifecycle.start()
        try:
            await register_runtime_services(lifecycle)
            async with inner_lifespan(fastapi_app):
                yield
        finally:
            await lifecycle.stop()

    app.router.lifespan_context = lifespan
    return app


app = create_vercel_app()
