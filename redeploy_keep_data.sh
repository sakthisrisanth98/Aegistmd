#!/bin/bash

set -e

if command -v docker-compose >/dev/null 2>&1; then
    COMPOSE_CMD="docker-compose"
elif docker compose version >/dev/null 2>&1; then
    COMPOSE_CMD="docker compose"
else
    echo "Docker Compose is not installed."
    exit 1
fi

echo "[INFO] Redeploying AegisMTD and keeping data, logs, and reports..."

mkdir -p data logs reports

$COMPOSE_CMD down
$COMPOSE_CMD up --build -d

echo "[INFO] Waiting for backend..."
sleep 5

echo "[INFO] Current containers:"
$COMPOSE_CMD ps

echo ""
echo "[DONE] Redeploy complete."
echo "Dashboard: http://127.0.0.1"
echo "Login: http://127.0.0.1/login.html"
