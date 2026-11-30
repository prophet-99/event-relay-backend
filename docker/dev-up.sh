#!/usr/bin/env bash
set -euo pipefail

readonly SCRIPT_DIRECTORY="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly PROJECT_DIRECTORY="$(cd -- "$SCRIPT_DIRECTORY/.." && pwd)"
readonly COMPOSE_FILE="$PROJECT_DIRECTORY/docker-compose-dev.yml"
readonly MAX_ATTEMPTS=30

cd "$PROJECT_DIRECTORY"

if ! command -v docker >/dev/null 2>&1; then
  echo "[x] Docker is required to start the development environment." >&2
  exit 1
fi

if [[ ! -f .env ]]; then
  echo "[x] .env is required. Copy .env.example and provide its required values." >&2
  exit 1
fi

read_env_value() {
  local key="$1"

  awk -F= -v key="$key" '
    { sub(/\r$/, "") }
    $1 == key { print $2; exit }
  ' .env
}

update_env_value() {
  local key="$1"
  local value="$2"
  local temporary_file

  temporary_file="$(mktemp ".env.tmp.XXXXXX")"

  awk -v key="$key" -v value="$value" '
    { sub(/\r$/, "") }
    $0 ~ "^" key "=" {
      print key "=" value
      next
    }
    { print }
  ' .env > "$temporary_file"

  mv "$temporary_file" .env
}

docker compose --env-file .env -f "$COMPOSE_FILE" up --build --detach --wait

SQS_QUEUE_NAME="$(read_env_value "SQS_QUEUE_NAME")"
AWS_REGION="$(read_env_value "AWS_REGION")"
SQS_QUEUE_URL=""

for ((attempt = 1; attempt <= MAX_ATTEMPTS; attempt++)); do
  if SQS_QUEUE_URL="$(
    docker compose --env-file .env -f "$COMPOSE_FILE" exec -T localstack \
      awslocal sqs get-queue-url --queue-name "$SQS_QUEUE_NAME" --region "$AWS_REGION" \
      --query "QueueUrl" --output text 2>/dev/null
  )"; then
    break
  fi

  sleep 1
done

if [[ -z "$SQS_QUEUE_URL" ]]; then
  echo "[x] LocalStack queue was not ready after ${MAX_ATTEMPTS} seconds." >&2
  exit 1
fi

update_env_value "SQS_QUEUE_URL" "$SQS_QUEUE_URL"

printf "Development environment is ready.\n"
printf "API health: http://localhost:8000/api/v1/health\n"
printf "LocalStack: http://127.0.0.1:4566\n"
printf "SQS_QUEUE_URL updated in .env.\n"
