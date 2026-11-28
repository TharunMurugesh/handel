# Handel Network

An industrial B2B network in which every business has its own loyal AI agent. Factories buy material at true landed cost and cost their quotes; suppliers keep live rate cards and answer requests; buyers find nearby verified sellers; job-work units win subcontracting gigs; payments sit with a licensed escrow partner until delivery and inspection. Handel earns the same fee whoever wins, so its agents never favour anyone.

**Docs:** start with [`docs/00-overview.md`](docs/00-overview.md), then [`01-requirements.md`](docs/01-requirements.md), [`02-specification.md`](docs/02-specification.md), [`03-architecture.md`](docs/03-architecture.md) and [`04-implementation-plan.md`](docs/04-implementation-plan.md) (current status in §2).

## Quick start

Needs Python 3.12, [uv](https://docs.astral.sh/uv/) and Docker (with Compose v2.24+).

```bash
uv sync                      # install
make check                   # lint, type-check, architecture contracts, tests

cp .env.example .env
docker compose up --build    # Postgres, MinIO, api, worker
curl localhost:8000/health/ready
```

Integration tests need a Postgres:

```bash
HANDEL_TEST_DATABASE_URL=postgresql+asyncpg://handel:handel@localhost:5432/handel make test
```

## Layout (architecture §3)

| Path | What lives there | May import |
|---|---|---|
| `handel/domain/` | State machines, rules engines, policy, models. Pure Python. | stdlib, Pydantic |
| `handel/application/` | Use cases and agent orchestration | domain, ports |
| `handel/ports/` | Interfaces: channel, speech, llm, storage, clock (escrow, verification, logistics, geo and anchor arrive in Ph0–Ph1) | domain |
| `handel/adapters/` | Implementations: chat channels, Sarvam, LLMs, Postgres, S3, partners, in-memory fakes, fixtures | ports, domain, application |
| `handel/interfaces/` | FastAPI routes, web app, worker entry points | everything |
| `handel/evals/` | Offline evaluation harness (spec §14) | — |
| `prompts/` | Versioned prompts, `prompts/<task>/vN.md` | — |
| `migrations/` | Alembic migrations, each reversible | — |

`lint-imports` enforces the layer order in CI; `tests/unit/test_architecture.py` enforces the domain allow-list.

## Model mode

`HANDEL_MODEL_MODE` controls the LLM and speech ports:

- `replay` (default): recorded fixtures only. A missing fixture is an error. CI always uses this.
- `record`: call the live provider and save the answer to `tests/fixtures/`. Spends money on the provider account.
- `live`: call the live provider, save nothing.

## Environments

`HANDEL_ENV` is one of `local`, `test`, `staging` or `production` (architecture §11.2).
