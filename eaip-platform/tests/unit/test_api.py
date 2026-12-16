"""Unit tests for the FastAPI HTTP entrypoint."""

from __future__ import annotations

from fastapi.testclient import TestClient

from eaip.api.app import create_app
from eaip.application.bootstrap import build_platform
from eaip.capabilities.capability import Capability
from eaip.health.checks import HealthReport, HealthStatus, callable_check
from eaip.lifecycle.phases import LifecyclePhase


def test_api_index_and_platform_status() -> None:
    platform = build_platform(configure_logging=False)
    platform.capabilities.register(Capability(name="demo.echo", title="Demo capability"))
    app = create_app(platform=platform, cors_origins=())

    with TestClient(app) as client:
        index_res = client.get("/api")
        assert index_res.status_code == 200
        assert index_res.json()["service"] == "eaip-platform"

        status_res = client.get("/api/platform")
        assert status_res.status_code == 200
        payload = status_res.json()
        assert payload["phase"] == LifecyclePhase.RUNNING
        assert payload["capabilities"] == ["demo.echo"]

    assert platform.phase is LifecyclePhase.STOPPED


def test_health_endpoint_healthy() -> None:
    platform = build_platform(configure_logging=False)
    app = create_app(platform=platform, cors_origins=())

    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == HealthStatus.HEALTHY


def test_health_endpoint_returns_503_when_unhealthy() -> None:
    platform = build_platform(configure_logging=False)

    async def failing_check() -> HealthReport:
        return HealthReport(
            component="database",
            status=HealthStatus.UNHEALTHY,
            message="unreachable",
        )

    platform.health.register(callable_check("database", failing_check))
    app = create_app(platform=platform, cors_origins=())

    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 503
        body = res.json()
        assert body["status"] == HealthStatus.UNHEALTHY
        assert body["children"][0]["component"] == "database"
