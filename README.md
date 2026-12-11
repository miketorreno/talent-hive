# Talent Hive

An AI-powered Telegram job board that connects employers and job seekers via a
Telegram bot. Automates generation of cover letters, resumes, and job descriptions.

![](public/talent-hive.png)

## Monorepo layout

- `packages/domain/` — pure entities + state machines (the single behavioral test seam)
- `packages/shared/` — common config/types and persistence shells
- `packages/ai/` — provider-agnostic LLM abstraction
- `packages/bot/` — Telegram gateway (long polling)
- `packages/worker/` — `arq` worker consuming AI generation jobs
- `infra/` — Terraform-managed AWS infrastructure

## Development

Local dependencies (PostgreSQL, Redis, and S3 via LocalStack for artifact
uploads) run in Docker:

```sh
docker compose up -d          # postgres :5432, redis :6379, s3 :4566
```

Install [Poetry](https://python-poetry.org) and [Nox](https://nox.thea.codes):

```sh
pip install poetry nox
```

Run all tasks (test, lint, typecheck):

```sh
nox
```

Run a single task:

```sh
nox -s test
nox -s lint
nox -s typecheck
```

The Postgres integration tests use the compose database automatically
(`postgresql://talent:hive@localhost:5432/talent_hive_test`); override with
`TH_TEST_DATABASE_URL` if needed. Run everything, including tests, in Docker:

```sh
docker compose --profile test run --rm tests
```

Run the bot and worker against the local stack:

```sh
cp .env.example .env           # fill in TH_TELEGRAM_TOKEN + AI keys
docker compose --profile app up --build
```

Or run the bot from source:

```sh
set -a; source .env; set +a   # TH_TELEGRAM_TOKEN, TH_DATABASE_URL, TH_REDIS_URL...
cd packages/bot && poetry install && poetry run talent-hive-bot
```

The bot and worker apply the Postgres schema on startup. Uploaded artifact files
go to S3 (or LocalStack locally) when `TH_S3_BUCKET` is set; otherwise they are
redelivered from Telegram by file id.

See `CONTEXT.md` for the domain vocabulary used across the codebase.

## CI/CD

- **CI** (`.github/workflows/ci.yml`): lint + test + typecheck on every PR and push to `main`.
- **CD** (`.github/workflows/deploy.yml`): on a green `main` run, builds the bot + worker
  images, pushes them to ECR, and runs `terraform apply` to deploy to ECS.
- **First-time AWS setup** (HITL): run `scripts/setup-aws-cicd.sh` to create the CI IAM
  user, wire AWS credentials and app secrets as GitHub secrets/variables, create the Terraform
  remote state backend, and validate. See `infra/README.md` for the deployment layout.
