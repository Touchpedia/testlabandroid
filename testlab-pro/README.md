# TestLab Pro (Phase 1)

Real-device QA automation harness for large Android labs. Phase 1 delivers the command line entry point, device discovery layer, core Play Store workflow skeleton, and shared utilities so that initial end-to-end runs can be validated.

## Prerequisites
- macOS or Linux host with Android Platform Tools (`brew install android-platform-tools`).
- Python 3.12 (`brew install python@3.12`).
- Connected Android devices with USB debugging enabled. Confirm with `adb devices`.
- Python packages (install in a virtual environment):
  ```bash
  pip install ppadb uiautomator2 PyYAML
  ```

## Quick Start
```bash
python main.py --task playstore --keyword "photo editor" --devices 5
```

Arguments:
- `--task`: `playstore`, `youtube`, or `instagram` (latter two pending implementation).
- `--keyword`: Search term passed to the selected workflow.
- `--devices`: Cap the number of devices for this run (defaults to all detected).
- `--config`: Optional path to override `config.yaml`.

### FastAPI Backend (Control Panel API)
```bash
uvicorn backend.app:create_app --factory --reload
```

- `GET /devices` — Returns current ADB device inventory.
- `POST /tasks/run` — Queues an automation workflow and returns a `task_id`.
- `GET /tasks/{task_id}` — Poll task status/results (in-memory storage for Phase 1).
- `WS /ws/tasks/{task_id}` — WebSocket stream pushing status updates every second.

### Docker Deployment (Unique TestLab Pro Stack)
```bash
cd testlab-pro
docker compose up --build
```

- Service name: `testlabpro_backend` exposed on host port `8085`.
- Container runs with USB passthrough (`privileged` + `/dev/bus/usb`) so attached devices are visible to ADB inside the container.
- Customize project name if desired: `COMPOSE_PROJECT_NAME=testlabpro docker compose up`.
- After launch visit `http://localhost:8085/docs` for interactive API docs.

## Repository Layout
- `main.py` – CLI orchestrator with asyncio concurrency.
- `device_manager.py` – ADB discovery and shell utilities.
- `test_tasks/playstore_test.py` – Play Store automation workflow (Phase 1).
- `utils/random_delay.py` – Human-like delay helpers.
- `utils/adb_helpers.py` – Common ADB shell wrappers.
- `backend/app.py` – FastAPI control panel API with REST + WebSocket endpoints.
- `Dockerfile`, `docker-compose.yml` – Containerized backend stack (unique naming).
- `.dockerignore` – Context size reduction for Docker builds.
- `requirements.txt` – Python dependency manifest.
- `config.yaml` – Default settings (engagement length, review templates).
- `PROJECT_NOTES.md` – Living document for requirements and project decisions.

## Phase 1 Current Limitations
- YouTube/Instagram workflows are placeholders.
- Error handling prefers to abort with clear messages rather than attempt retries.
- Streaming/dashboard services are not yet integrated.

Use `PROJECT_NOTES.md` to keep track of scope changes and next-phase plans.
