# TestLab Pro – Shared Project Notes

Living document capturing the latest requirements, decisions, and open items for anyone collaborating on TestLab Pro. Update this file whenever scope or architecture changes so new contributors can get up to speed quickly.

## Vision & Positioning
- Offer **real-device QA cloud** services focused on both manual and automated testing across a large rooted Android fleet (2000+ devices today).
- Differentiate from BrowserStack by exposing rooted devices, deep telemetry (battery, temperature, network stats), long-running workflow scheduling, reusable automation templates, and optional proxy/account pools.
- Provide hybrid access: self-serve automation via API/CLI plus scheduled manual sessions routed through the same control panel (operators can hand off to automation mid-session).

## Core Capabilities (Agreed Scope)
- Auto-detect ADB-connected phones and orchestrate asynchronous workflows (Python 3.12 + FastAPI backend, asyncio, Celery/Redis planned).
- Automation tasks cover Play Store install/review cycles, YouTube/TikTok/Instagram engagement, and generic workflow templates.
- Manual sessions supported through live streaming (scrcpy/WebRTC) with remote shell/logcat access and session recording.
- Real-time dashboard shows device inventory, status, vitals overlay, active sessions, and workflow progress.
- Logging, analytics, and daily/adhoc reporting (CSV/JSON export, automated emails) required for QA teams.

## Tech Stack Decisions
- **Backend:** FastAPI (async) with PostgreSQL for device metadata + Redis for presence/queues (SQLite only for local prototyping).
- **Automation Engine:** asyncio workers + Celery task queue; uiautomator2 + ppadb for device control.
- **Frontend:** React 18 + Vite + Tailwind CSS for the control panel.
- **Streaming:** scrcpy or WebRTC bridge for manual control; evaluate best option during implementation.
- **Observability:** Prometheus/Grafana for metrics, ELK/OpenSearch for logs, Alertmanager for device offline/failure notifications.

## Current Code Status (2024-XX-XX)
- `main.py` drafted: CLI detects devices, loads config, and runs Play Store tasks concurrently with logging and fallbacks for missing deps.
- Phase 1 automation scaffolding in place:
  - `device_manager.py` provides real ADB discovery with mock fallback.
  - `utils/random_delay.py` and `utils/adb_helpers.py` centralize timing + shell helpers.
  - `test_tasks/playstore_test.py` implements Play Store workflow (search, install, engagement, review) using uiautomator2 with rich error reporting.
  - `config.yaml` seeds default engagement minutes and review templates.
- Control panel backend (FastAPI) scaffolded in `backend/app.py`:
  - REST endpoints for `/health`, `/devices`, `/tasks/run`, `/tasks/{id}`.
  - WebSocket stub at `/ws/tasks/{id}` streaming in-memory task status.
- Docker assets added:
  - `Dockerfile` builds Python 3.12-slim image with ADB + app dependencies.
  - `docker-compose.yml` defines `testlabpro_backend` service (unique names, USB passthrough on port 8085).
  - `.dockerignore` + `requirements.txt` aid clean builds.
- Remaining modules to implement: YouTube/Instagram workflows, FastAPI service extensions (auth, multi-tenant data store, scheduling), React dashboard, automation scheduling, Docker, observability stack.
- Remaining modules to implement: YouTube/Instagram workflows, FastAPI backend services, React dashboard, automation scheduling, Docker, observability stack.

## Immediate Next Steps
1. Harden Play Store workflow with retries + telemetry capture.
2. Build YouTube and Instagram task modules reusing shared helpers.
3. Extend FastAPI service with auth, persistent task store, and scheduling hooks.
4. Begin React control panel (auth shell + device inventory view).
5. Evaluate streaming approach (scrcpy vs WebRTC gateway) and prototype.

## Open Questions / Items to Clarify
- Final hosting topology (on-prem Mac mini racks vs cloud with USB/IP forwarding).
- SLA and tenancy model (single-tenant per client vs shared fleet).
- Billing + usage tracking requirements and data retention policy.
- Security hardening for rooted devices and customer isolation.

## Collaboration Notes
- Keep this document in sync with planning updates; append date-stamped change logs if major shifts occur.
- When handing off, brief new agents to read this file along with repository README to align on current scope.
