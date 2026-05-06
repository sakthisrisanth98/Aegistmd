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

echo "[WARNING] This will remove current containers and clear runtime data."
read -p "Continue with clean redeploy? (y/N): " -n 1 -r
echo

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "[INFO] Cancelled."
    exit 0
fi

echo "[INFO] Performing clean redeploy..."

$COMPOSE_CMD down

mkdir -p data logs reports
rm -rf data/* logs/* reports/*

$COMPOSE_CMD up --build -d

echo "[INFO] Current containers:"
$COMPOSE_CMD ps

echo ""
echo "[DONE] Clean redeploy complete."
echo "Dashboard: http://127.0.0.1"
echo "Login: http://127.0.0.1/login.html"
