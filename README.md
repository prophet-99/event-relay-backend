# Event Relay

[![Coverage Status](https://coveralls.io/repos/github/prophet-99/event-relay-backend/badge.svg?branch=main)](https://coveralls.io/github/prophet-99/event-relay-backend?branch=main)

Event Relay is a FastAPI backend for authenticated, multi-channel notification
delivery. It persists notification work, publishes it through an outbox, and
delivers it asynchronously with dedicated workers.

## Stack

- **FastAPI** and **Pydantic** — HTTP API and validation.
- **SQLAlchemy** and **PostgreSQL** — persistence.
- **Alembic** — versioned database migrations.
- **Amazon SQS** — asynchronous delivery transport.
- **LocalStack** — local SQS emulation in Development and QA.
- **Docker Compose** — reproducible Development, QA, and Production-like environments.
- **uv**, **Ruff**, **pytest**, **Coverage**, and **Coveralls** — dependencies and quality checks.

## Architecture

The project is a feature-oriented modular monolith. HTTP concerns remain in
routers, application rules in services and handlers, and infrastructure details
in adapters.

```text
src/
├── app/
│   ├── api/             # API composition and health endpoint
│   ├── auth/            # Authentication use cases and HTTP boundary
│   ├── db/              # SQLAlchemy engine, sessions, ORM base
│   ├── notifications/   # Notification lifecycle and delivery handler
│   ├── outbox_events/   # Transactional outbox and SQS adapters
│   ├── schedules/       # User schedules
│   ├── security/        # JWT and password infrastructure
│   └── users/           # User CRUD
└── workers/
    ├── outbox_publisher_worker.py
    └── notification_delivery_worker.py
```

The observable delivery path is:

```text
API → PostgreSQL notification + outbox event → outbox publisher → SQS
    → notification-delivery worker → notification state
```

See [the event-state flow](docs/EVENT_STATE_FLOW.md) and
[security notes](docs/SECURITY.md) for the detailed state and security rules.

## Prerequisites

- Python version from `.python-version`.
- [uv](https://docs.astral.sh/uv/).
- Docker Desktop for Development, QA, LocalStack, and PostgreSQL.
- A LocalStack authentication token for Development and QA.

## Environment configuration

Create the local environment file:

```bash
cp .env.example .env
```

Configure these values in `.env`:

| Group | Variables | Purpose |
| --- | --- | --- |
| PostgreSQL | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Initializes the local Dev/QA PostgreSQL container. |
| Application database | `DATABASE_URL` | Used by local CLI tools and direct local execution. Docker services derive an internal URL using the `postgres` service name. |
| AWS/SQS | `AWS_REGION`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `SQS_QUEUE_URL` | SQS client configuration. |
| LocalStack | `LOCALSTACK_AUTH_TOKEN`, `SQS_QUEUE_NAME`, `SQS_ENDPOINT_URL` | Required only in Development and QA. The startup scripts discover and write `SQS_QUEUE_URL`. |
| JWT | `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Authentication configuration. |

Never commit `.env`, real AWS credentials, JWT secrets, or LocalStack tokens.

## Development

The Development environment mounts `src/` for FastAPI reload and starts:

- PostgreSQL on `127.0.0.1:5432`;
- LocalStack/SQS on `127.0.0.1:4566`;
- the `migrate` one-shot service;
- the API on `http://localhost:8000`;
- the outbox publisher and notification-delivery workers.

```bash
./docker/dev-up.sh
```

The script waits for health checks, applies pending Alembic migrations, and
discovers the LocalStack queue URL into `.env`.

Check the API:

```bash
curl http://localhost:8000/api/v1/health
```

Stop Development without deleting persistent volumes:

```bash
docker compose --env-file .env -f docker-compose-dev.yml down
```

## QA

QA uses immutable application images, a PostgreSQL volume distinct from
Development, LocalStack/SQS, and both workers.

```bash
./docker/qa-up.sh
```

Development and QA expose the same host ports, so run one at a time on a local
machine. Stop QA while preserving its volumes:

```bash
docker compose --env-file .env -f docker-compose-qa.yml down
```

To remove QA data as well, use the intentionally destructive command:

```bash
docker compose --env-file .env -f docker-compose-qa.yml down --volumes
```

## Production

Production does not run LocalStack or PostgreSQL. The deployment platform must
provide a managed PostgreSQL `DATABASE_URL`, real AWS/SQS configuration, and
JWT settings. The `migrate` service applies `alembic upgrade head` before the
API starts; workers wait for the API health check.

Required deployment variables:

```text
DATABASE_URL
AWS_REGION
SQS_QUEUE_URL
JWT_SECRET_KEY
```

AWS credentials are normally supplied by the platform credential provider. If
that is not available, provide `AWS_ACCESS_KEY_ID` and
`AWS_SECRET_ACCESS_KEY` as deployment secrets.

```bash
docker compose -f docker-compose-prod.yml up --build -d
docker compose -f docker-compose-prod.yml logs -f
```

## Database migrations

Alembic is the source of truth for the PostgreSQL schema. The application does
not call `create_all()` at startup.

Development and QA run `alembic upgrade head` through their `migrate` Compose
service. The equivalent explicit commands for Development are:

```bash
# Apply pending revisions.
docker compose --env-file .env -f docker-compose-dev.yml run --rm migrate

# Show the database revision.
docker compose --env-file .env -f docker-compose-dev.yml run --rm migrate alembic current

# Compare SQLAlchemy models with the current database schema.
docker compose --env-file .env -f docker-compose-dev.yml run --rm migrate alembic check
```

Generate a migration only after changing a SQLAlchemy model, then inspect the
generated `upgrade()` and `downgrade()` before applying it:

```bash
docker compose --env-file .env -f docker-compose-dev.yml run --rm migrate \
  alembic revision --autogenerate -m "describe schema change"
```

Rollback the most recent revision only after assessing data loss:

```bash
docker compose --env-file .env -f docker-compose-dev.yml run --rm migrate \
  alembic downgrade -1
```

`downgrade` can be destructive. For example, dropping a new column preserves
the rows but permanently removes every value stored in that column. Verify
rollbacks against an isolated temporary database before using them in a shared
environment.

For an existing database created before Alembic, use `alembic stamp head` only
after confirming that its schema matches the baseline. `stamp` records the
revision; it does not create or alter tables.

## Local commands and quality

Install dependencies:

```bash
uv sync
```

Run static checks:

```bash
uv run ruff check .
```

The full test suite needs LocalStack available on `localhost:4566`; start
Development first with `./docker/dev-up.sh`.

```bash
uv run pytest
```

Measure and enforce line coverage:

```bash
uv run coverage erase
uv run coverage run -m pytest
uv run coverage report
```

Coverage must remain at or above **80%**. The report reads `.coverage`, prints
the result, and exits with an error below the threshold. Generate the Cobertura
report consumed by Coveralls with:

```bash
uv run coverage xml
```

## Continuous integration

GitHub Actions runs on pushes and pull requests targeting `main`:

```text
uv sync --frozen
→ Ruff
→ pytest under Coverage
→ 80% coverage gate
→ Cobertura XML
→ Coveralls upload
```

The workflow starts a LocalStack service and requires these repository secrets:

```text
COVERALLS_REPO_TOKEN
LOCALSTACK_AUTH_TOKEN
```

## Design decisions

- **Transactional outbox:** notification persistence and the event to publish
  share the database transaction, avoiding lost publication work.
- **Dedicated workers:** HTTP requests do not wait for delivery; workers publish
  outbox events and consume SQS messages independently.
- **LocalStack only outside Production:** Development and QA emulate SQS while
  Production targets AWS.
- **Alembic instead of startup schema creation:** database evolution is
  reviewed, versioned, reproducible, and reversible when the change permits it.
- **Coverage as a quality gate:** the 80% line-coverage threshold protects the
  tested behavior in local development and CI.
