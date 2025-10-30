#!/usr/bin/env bash
set -e
adb start-server >/dev/null 2>&1 || true
if [ -n "$ADB_TARGET" ]; then
  for i in 1 2 3; do adb connect "$ADB_TARGET" && break || sleep 1; done
fi
exec uvicorn backend.app:create_app --factory --host 0.0.0.0 --port 8000
