#!/usr/bin/env bash
# Runs once, before the containers start (initializeCommand in devcontainer.json).
# Creates .devcontainer/.env with a random Postgres password. That file is git-ignored: never committed.
set -euo pipefail
ENV_FILE="$(dirname "$0")/.env"
[ -f "$ENV_FILE" ] && exit 0
PASSWORD="$(head -c 18 /dev/urandom | od -An -tx1 | tr -d ' \n')"   # 36 hex characters
cat > "$ENV_FILE" <<VARS
POSTGRES_USER=hermez
POSTGRES_PASSWORD=$PASSWORD
DATABASE_URL=postgresql://hermez:$PASSWORD@localhost:5432/hermez
VARS
echo "created $ENV_FILE (random Postgres password)"
