#!/usr/bin/env bash
# Runs auth/user/assessment in the background and the gateway on the public port.
set -u
ROOT="$(cd "$(dirname "$0")" && pwd)/services"
run() { # name dir port
  ( cd "$ROOT/$2" && PYTHONPATH="$ROOT/$2" exec uvicorn app.main:app --host 127.0.0.1 --port "$3" --log-level warning ) &
}
run auth auth-service 8001
run user user-service 8002
run assessment assessment-service 8003
sleep 3
cd "$ROOT/api-gateway" && PYTHONPATH="$ROOT/api-gateway" exec uvicorn app.main:app --host 0.0.0.0 --port 7860
