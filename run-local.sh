#!/usr/bin/env bash
# ─── KYP Local Dev Startup ────────────────────────────────────────────────────
# Runs all services using SQLite (no Docker/PostgreSQL needed).
# Ports: api-gateway=8000, auth=8001, user=8002, assessment=8003
# Web:   http://localhost:3000
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
SERVICES_DIR="$ROOT/services"
LOG_DIR="$ROOT/logs"
NVM_NODE="$HOME/.nvm/versions/node/v20.20.2/bin/node"
NPM="$NVM_NODE $HOME/.nvm/versions/node/v20.20.2/lib/node_modules/npm/bin/npm-cli.js"

mkdir -p "$LOG_DIR"

# Shared secret so api-gateway can verify tokens signed by auth-service.
# Exported as a real env var (pydantic-settings ignores unknown os.environ keys,
# but errors on unknown keys found in a .env file).
export JWT_SECRET_KEY="${JWT_SECRET_KEY:-change-me-to-a-long-random-secret-min-32-chars}"

# ─── Helpers ──────────────────────────────────────────────────────────────────

kill_port() {
  local port=$1
  lsof -ti :"$port" | xargs kill -9 2>/dev/null || true
}

wait_for_port() {
  local port=$1 name=$2
  local tries=0
  while ! curl -sf "http://localhost:$port/health" > /dev/null 2>&1; do
    tries=$((tries + 1))
    if [ $tries -ge 20 ]; then
      echo "  ✗ $name failed to start (port $port)"
      return 1
    fi
    sleep 1
  done
  echo "  ✓ $name up on :$port"
}

start_service() {
  local name=$1 port=$2 dir="$SERVICES_DIR/$3" db_url="${4:-}"
  kill_port "$port"
  # Run from the service dir so env_file=".env" resolves to the service's own
  # .env (or none), not the project-wide root .env which carries extra keys.
  (
    cd "$dir"
    [ -n "$db_url" ] && export DATABASE_URL="$db_url"
    PYTHONPATH="$dir" exec "$dir/.venv/bin/uvicorn" app.main:app \
      --host 0.0.0.0 --port "$port" \
      --log-level warning
  ) > "$LOG_DIR/${name}.log" 2>&1 &
  echo $! > "$LOG_DIR/${name}.pid"
}

stop_all() {
  echo ""
  echo "Stopping services…"
  for pid_file in "$LOG_DIR"/*.pid; do
    [ -f "$pid_file" ] || continue
    pid=$(cat "$pid_file")
    kill "$pid" 2>/dev/null || true
    rm -f "$pid_file"
  done
  # Also kill the web dev server if running
  kill_port 3000
  echo "Done."
}

trap stop_all EXIT INT TERM

# ─── Start Python services ────────────────────────────────────────────────────

echo ""
echo "Starting KYP services…"
echo ""

start_service auth-service       8001 auth-service       "sqlite+aiosqlite:///./kyp_auth.db"
start_service user-service       8002 user-service       "sqlite+aiosqlite:///./kyp_users.db"
start_service assessment-service 8003 assessment-service "sqlite+aiosqlite:///./kyp_assessments.db"
start_service api-gateway        8000 api-gateway

sleep 2

wait_for_port 8001 "auth-service"
wait_for_port 8002 "user-service"
wait_for_port 8003 "assessment-service"
wait_for_port 8000 "api-gateway"

# ─── Start web frontend ───────────────────────────────────────────────────────

echo ""
echo "Starting web frontend…"
cd "$ROOT/apps/web"
PATH="$HOME/.nvm/versions/node/v20.20.2/bin:$PATH" \
  npm run dev &
WEB_PID=$!
echo $WEB_PID > "$LOG_DIR/web.pid"
sleep 3

echo ""
echo "─────────────────────────────────────────────────"
echo "  KYP is running!"
echo ""
echo "  Web   →  http://localhost:3000"
echo "  API   →  http://localhost:8000"
echo ""
echo "  Logs  →  $LOG_DIR/"
echo ""
echo "  Press Ctrl+C to stop everything"
echo "─────────────────────────────────────────────────"
echo ""

wait $WEB_PID
