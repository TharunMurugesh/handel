# Handel Network

An industrial B2B network in which every business has its own loyal AI agent. Factories buy material at true landed cost and cost their quotes; suppliers keep live rate cards and answer requests; buyers find nearby verified sellers; job-work units win subcontracting gigs; transporters bid on freight; every order's money is recorded in Handel's own ledger. Handel earns the same fee whoever wins, so its agents never favour anyone.

**Built in-house.** Handel's own code and data do the work. Outside services are used only as seven listed relaxations (REL-01 to REL-07: escrow partner, hosted model and speech until self-hosted models pass the evals, chat delivery, OTP/email delivery, commodity hosting, phone calls later), each behind a port with an in-memory fake. See [`docs/external-dependencies.md`](docs/external-dependencies.md).

**Docs:** start with [`docs/00-overview.md`](docs/00-overview.md), then [`01-requirements.md`](docs/01-requirements.md), [`02-specification.md`](docs/02-specification.md), [`03-architecture.md`](docs/03-architecture.md), [`04-implementation-plan.md`](docs/04-implementation-plan.md) (phases, gates, status) and [`05-build-plan.md`](docs/05-build-plan.md) (tasks and sprints).

## Quick start (offline, no keys)

Needs Python 3.12, [uv](https://docs.astral.sh/uv/) and Docker (with Compose v2.24+).

```bash
uv sync
make check

docker compose up --build
curl localhost:8000/health/ready
```

No `.env` and no external keys are needed: models and speech replay recorded fixtures, payments run in direct mode on Handel's own ledger, storage and audit anchors are files on a volume (NF-15).

To set secrets locally, copy `.env.example` to `.env`. Generate each key with `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Enabling a feature without its settings stops startup with the names of the missing settings.

Integration tests need a Postgres:

```bash
HANDEL_TEST_DATABASE_URL=postgresql+asyncpg://handel:handel@localhost:5432/handel make test
```

Optional compose profiles: `--profile s3` (self-hosted S3-compatible storage), `--profile models` (self-hosted model server), `--profile observability` (OpenTelemetry collector, Prometheus, Loki, Grafana).

## Checks

`make check` runs lint, types, architecture contracts, the licence check ([`docs/licenses.md`](docs/licenses.md)), the secret scan, the docs cross-reference check and the tests. CI runs the same steps plus `pip-audit`.

## Layout (architecture §3)

| Path | What lives there | May import |
|---|---|---|
| `handel/domain/` | State machines, rules engines (including the own ledger), policy, models. Pure Python. | stdlib, Pydantic |
| `handel/application/` | Use cases and agent orchestration | domain, ports |
| `handel/ports/` | Interfaces: channel, speech, llm, storage, clock, payments, otp, notify, geo, ocr, anchor | domain |
| `handel/adapters/` | Implementations: in-memory fakes, Handel's own payments, geo, anchors and file storage, Postgres, fixtures, self-hosted model and speech, and (as optional extras) hosted relaxations | ports, domain, application |
| `handel/interfaces/` | FastAPI routes, web app, worker entry points, CLI | everything |
| `handel/evals/` | Offline evaluation harness (spec §14) | — |
| `tools/` | Licence check, secret scan, docs cross-reference check | — |
| `prompts/` | Versioned prompts, `prompts/<task>/vN.md` | — |
| `migrations/` | Alembic migrations, each reversible | — |
| `deploy/` | Configuration for self-hosted services (observability) | — |

`lint-imports` enforces the layer order and keeps `application/` on ports only; `tests/unit/test_architecture.py` enforces the domain allow-list and that each vendor SDK is imported only inside its own adapter.

## Providers and modes

Each LLM task family (`understanding`, `extraction`, `planning`, `writing`, `calls`) and each speech direction (`stt`, `tts`) has its own provider setting: `fixture` (default), `self_hosted` or `hosted`, e.g. `HANDEL_LLM_PROVIDER_UNDERSTANDING=self_hosted`.

`HANDEL_MODEL_MODE` controls how live providers are called:

- `replay` (default): recorded fixtures only. A missing fixture is an error. CI always uses this.
- `record`: call the provider and save the answer to `tests/fixtures/`. Spends money.
- `live`: call the provider, save nothing.

`HANDEL_PAYMENTS_MODE` is `direct` (default: parties pay each other, recorded in the own ledger, labelled unprotected), `simulator` (Handel's own escrow simulator, for tests and staging) or `partner` (a licensed escrow partner, REL-01).

Self-hosted adapters need the `selfhosted` extra: `uv sync --extra selfhosted`.

## Environments

`HANDEL_ENV` is one of `local`, `test`, `staging` or `production` (architecture §11.2). Production refuses fixtures, the escrow simulator and in-memory OTP or storage.
