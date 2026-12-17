<div align="center">
  <img src="assets/banner.jpg" alt="EAIP — Enterprise Autonomous Intelligence Platform" width="100%" />
</div>

# EAIP — Enterprise Autonomous Intelligence Platform

Unified monorepo combining the EAIP Python platform and Next.js frontend applications—built for **composable, observable, and policy-governed multi-agent orchestration** (`ai_governance`, `guardrails`, `audit_chain`, `provider_routing`, `ai_cost`, `model_evaluation`, and `mcp`).

- **Live Deployment (Vercel):** https://eaip-psi.vercel.app
- **API Health:** https://eaip-psi.vercel.app/api/health
- **Platform Status:** https://eaip-psi.vercel.app/api/platform
- **API Docs:** https://eaip-psi.vercel.app/api/docs

## Repository Structure

- [`eaip-platform/`](eaip-platform/) — Python 3.11–3.13 platform core and FastAPI ASGI entrypoint (`main:app`, `src/eaip/api/app.py`).
- [`eaip-frontend/`](eaip-frontend/) — `pnpm` + Turborepo monorepo containing the Next.js 15 frontend applications (`apps/enterprise-console`, `apps/administration`, `apps/mission-control`, `apps/mobile`, `apps/workspace`) and shared `@eaip/*` packages.
- [`vercel.json`](vercel.json) — Vercel Services configuration routing `/api` and `/api/(.*)` to `eaip-platform` and `/(.*)` to `eaip-frontend/apps/enterprise-console`.
