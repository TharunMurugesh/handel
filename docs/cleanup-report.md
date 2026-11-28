# Handel Network — v1.1 Cleanup Report

| | |
|---|---|
| **Date** | 2026-11-28 |
| **Branch** | `build-own-v1.1` (from `main` at `df17b39`) |
| **Brief** | Clean the repo of hackathon leftovers, make it build-own first, update the docs to v1.1, write the build plan |
| **Open items** | [`review-open-items.md`](review-open-items.md) |

## 1. Baseline

Docs were v1.0 (header `Version | 1.0`, product "Handel Network"), so the work went ahead.

| Check | Before any change (`2315eb0`) | After (this branch) |
|---|---|---|
| `make check`, no database | Green: ruff, mypy (65 files), 2 import contracts, **180 passed, 24 skipped**, domain coverage 100% | Green: ruff, mypy (95 files), **4** import contracts, licence check, secret scan, docs check, domain coverage 100% |
| Full suite with Postgres 18 (`HANDEL_TEST_DATABASE_URL`) | **204 passed** | **288 passed**, 0 skipped |
| Offline boot (no external keys) | Not checked | Fresh database → `alembic upgrade head` (0001–0003) → api and worker started with only `HANDEL_DATABASE_URL`: `GET /health/ready` = **200** (`database: ok`), worker heartbeat `db=ok` |
| `docker compose up` | Not run (no Docker on the machine) | Not run (no Docker on the machine): RO-06, RO-07, build plan B-005 |

No failures existed before the change, so none were fixed silently. The 24 skips are the integration tests, which skip without a database; with a local Postgres 18 they all pass.

## 2. Commits

| Commit | Concern | What it changed | Proved by |
|---|---|---|---|
| `c88d3dd` | docs | The v1.0 business-product documents as found in the working tree (overview, evidence register, review fixes, 01–04, accounts) | Baseline for this work |
| `2315eb0` | cleanup | Explanatory comments removed across code and config (an earlier request); `type: ignore` and `pragma: no cover` kept | `make check` green |
| `80697e9` | cleanup | Hackathon leftovers removed: `prod-demo` → `production`; "Demo" test labels → "Sample" (DT-03); P0–P7 references → H0–H2 history or build-plan workstreams; root README replaced by the v1.0 README (moved from `docs/`, links fixed) | `make check`; the grep in §4 |
| `d3b48b0` | config | Settings split into core and one block per relaxation REL-01..07; per-family `fixture`/`self_hosted`/`hosted` providers; `calls_enabled` off by default; fail-fast with the missing `HANDEL_` names; production refuses fixtures, the simulator and in-memory OTP/storage; `handel/flags.py` per environment and cluster, capped by settings | `tests/unit/test_config.py`, `tests/unit/test_flags.py` |
| `2fd0e33` | build/CI | In-house licence check and secret scan in `make check` and CI; import contracts: application on ports only, HTTP clients only in adapters; AST test: each vendor SDK only inside its own adapter | `tests/unit/test_tools.py`, `tests/unit/test_architecture.py` |
| `5809067` | domain | Own double-entry ledger rules (RULE-LG1..LG6), straight-line distance (RULE-G1), own one-time codes (REL-05) | `tests/unit/domain/test_ledger.py` (Hypothesis conservation property), `tests/unit/domain/test_distance_and_otp.py`; domain coverage 100% |
| `7ad5eb1` | ports | Ports `payments`, `otp`, `notify`, `geo`, `ocr`, `anchor` with in-memory fakes; own escrow simulator and direct mode; own geo; signed write-once file anchors with replica and verify; filesystem storage; self-hosted LLM (OpenAI-compatible) and speech adapter stubs; `httpx` moved to an optional `selfhosted` extra | `tests/unit/test_build_own_ports.py` |
| `b2ee64a` | ledger | Migration 0003: `money` schema, append-only ledger tables, deferred balance trigger, two-party RLS; `PostgresLedgerStore`; SQL comments removed from 0002 (no schema change) | `tests/integration/test_ledger_store.py` |
| `2063ed7` | compose | PostGIS image; filesystem storage and anchors on a volume; optional profiles `s3`, `models`, `observability` with config in `deploy/observability/`; writable `/app/var` | Offline boot in §1 |
| (docs commit) | docs | Docs v1.1 (00–04, review fixes), new `05-build-plan.md`, `external-dependencies.md`, `licenses.md`, `review-open-items.md`, this report; `accounts.md` now a pointer; root README; `tools/check_docs.py` in `make check` and CI | `tools/check_docs.py`; `tests/unit/test_tools.py::test_docs_*` |

## 3. Inventory

**K** keep, **C** change, **R** remove, **A** add.

### 3.1 Files

| Path | Status | Reason |
|---|---|---|
| `handel/domain/**` (existing) | K | Rules, cases, policy and models unchanged in behaviour |
| `handel/domain/rules/ledger.py`, `distance.py`, `policy/otp.py` | A | Own ledger, distance and OTP (§2.2 of the brief) |
| `handel/ports/channel.py`, `clock.py`, `speech.py`, `storage.py` | K | Already Handel-typed |
| `handel/ports/llm.py` | C | Docstring: hackathon phase reference |
| `handel/ports/payments.py`, `otp.py`, `notify.py`, `geo.py`, `ocr.py`, `anchor.py` | A | New ports with Handel's own types |
| `handel/adapters/memory/*` (existing) | K | Fakes |
| `handel/adapters/memory/payments.py`, `otp.py`, `notify.py`, `geo.py`, `ocr.py`, `anchor.py` | A | A fake for every new port |
| `handel/adapters/payments/own.py`, `geo/`, `anchor/`, `filesystem/` | A | Own implementations |
| `handel/adapters/llm_self_hosted/`, `speech_self_hosted/`, `http_transport.py` | A | REL-02/REL-03 targets behind an injectable transport |
| `handel/adapters/fixtures/*` | C | Docstrings: "free-tier quota", "demo replay mode" |
| `handel/adapters/postgres/*` (existing) | K | Runtime from H2 |
| `handel/adapters/postgres/db.py` | C | Docstring: phase reference |
| `handel/adapters/postgres/ledger.py` | A | Own ledger store |
| `handel/application/**` | K | Empty packages; use cases come with the build plan |
| `handel/interfaces/http/app.py`, `worker/main.py` | C | Docstrings: phase references |
| `handel/interfaces/cli.py`, `worker/loops.py`, `ratelimit.py` | K | — |
| `handel/config.py` | C | Core plus relaxation blocks; validation |
| `handel/flags.py` | A | In-house feature flags |
| `handel/evals/` | K | Harness comes in B-067 |
| `migrations/versions/0001_baseline.py` | K | — |
| `migrations/versions/0002_runtime.py` | C | Docstring "P2" → "H2"; SQL comments removed; no schema change |
| `migrations/versions/0003_ledger.py` | A | Own ledger |
| `tests/**` (existing) | C | "Demo" → "Sample"; phase names; fixtures unchanged |
| `tests/unit/test_config.py`, `test_flags.py`, `test_tools.py`, `test_build_own_ports.py`, `domain/test_ledger.py`, `domain/test_distance_and_otp.py`, `integration/test_ledger_store.py` | A | Tests for every change |
| `tests/data/q03_landed_cost_cases.json` | C | Status text: "P1 gate" → "H1 gate (Q-03)" |
| `tools/check_licenses.py`, `scan_secrets.py`, `check_docs.py` | A | CI guards |
| `deploy/observability/*` | A | Self-hosted observability config |
| `prompts/.gitkeep` | K | Prompts come in B-063 |
| `pyproject.toml` | C | Description; `selfhosted` extra; contracts; ruff per-file ignore for `tools/` |
| `uv.lock` | C | Relocked for the `selfhosted` extra |
| `Makefile` | C | `licenses`, `secrets`, `docs` targets in `check` |
| `Dockerfile` | C | Writable `/app/var` |
| `docker-compose.yml` | C | PostGIS; filesystem storage; profiles |
| `.env.example` | C | Regrouped core then REL blocks; no keys needed |
| `.gitignore` | C | `var/` |
| `.dockerignore`, `alembic.ini` | K | — |
| `.github/workflows/ci.yml` | C | Licence check, secret scan, docs check; hackathon wording removed |
| `README.md` | C | Replaced by the business README; build-own and offline quick start |
| `docs/README.md` | R | Duplicate of the README with broken links; moved to the root |
| `docs/00`–`04`, `review-fixes.md` | C | v1.1 |
| `docs/accounts.md` | C | One-line pointer |
| `docs/05-build-plan.md`, `external-dependencies.md`, `licenses.md`, `review-open-items.md`, `cleanup-report.md` | A | Deliverables |
| `docs/00-evidence.md` | K | Template, unchanged |

### 3.2 Dependencies

| Dependency | Before | After | Reason |
|---|---|---|---|
| fastapi, uvicorn[standard], pydantic, pydantic-settings, sqlalchemy[asyncio], asyncpg, alembic, tzdata | runtime | runtime (K) | All used; permissive licences |
| httpx | dev only | dev **and** optional extra `selfhosted` (C) | Self-hosted adapters' default transport; never a core dependency |
| pytest, pytest-asyncio, pytest-cov, hypothesis, ruff, mypy, import-linter, pip-audit | dev | dev (K) | — |
| Vendor SDKs (anthropic, Telegram, Sarvam, payment, S3) | none | none (K) | Will be optional extras inside their adapters (vendor-SDK contract) |

No dependency was unused, so none were removed. Licences of all 73 installed distributions are in [`licenses.md`](licenses.md) §4.

### 3.3 Settings and environment variables

| Setting (`HANDEL_…`) | Status | Group |
|---|---|---|
| `ENV` (`prod-demo` → `production`), `DATABASE_URL`, `MODEL_MODE`, `FIXTURES_DIR`, worker timings, `PHONE_ENCRYPTION_KEY`, `PHONE_HASH_KEY` | K/C | Core |
| `FLAGS_FILE`, `STORAGE_BACKEND`, `STORAGE_DIR`, `ANCHOR_DIR`, `ANCHOR_REPLICA_DIR`, `ANCHOR_SIGNING_KEY` | A | Core |
| `S3_ENDPOINT_URL` (default now empty), `S3_BUCKET`, `S3_ACCESS_KEY`, `S3_SECRET_KEY` | C | Core storage, used only when `STORAGE_BACKEND=s3` |
| `PAYMENTS_MODE`, `PAYMENTS_PARTNER_NAME`, `PAYMENTS_PARTNER_API_KEY`, `PAYMENTS_PARTNER_WEBHOOK_SECRET` | A | REL-01 |
| `LLM_PROVIDER_{UNDERSTANDING,EXTRACTION,PLANNING,WRITING,CALLS}`, `LLM_SELF_HOSTED_BASE_URL`, `LLM_SELF_HOSTED_MODEL` | A | REL-02 |
| `ANTHROPIC_API_KEY` | K | REL-02 |
| `SPEECH_PROVIDER_STT`, `SPEECH_PROVIDER_TTS`, `SPEECH_SELF_HOSTED_BASE_URL` | A | REL-03 |
| `SARVAM_API_KEY` | K | REL-03 |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET` | K | REL-04 |
| `WHATSAPP_ENABLED`, `WHATSAPP_ACCESS_TOKEN` | A | REL-04 |
| `OTP_PROVIDER`, `SMS_GATEWAY_API_KEY`, `EMAIL_RELAY_URL` | A | REL-05 |
| `CALLS_ENABLED` | A | REL-07 (default off) |
| `VOBIZ_AUTH_ID`, `VOBIZ_AUTH_TOKEN`, `VOBIZ_NUMBER`, `PUBLIC_BASE_URL` | K | REL-07, required only when calls are on |

### 3.4 Compose services

| Service | Before | After | Reason |
|---|---|---|---|
| `postgres` | `postgres:16-alpine` | `postgis/postgis:16-3.4-alpine` (C) | PostGIS for own distance and radius search |
| `minio` | always on | profile `s3` (C) | Filesystem storage is the default; MinIO (AGPL) run unmodified when needed |
| `api`, `worker` | S3 endpoint set | filesystem storage and anchors on the `appdata` volume (C) | Offline, no keys |
| `model-server` | — | profile `models` (A) | Self-hosted model target (REL-02) |
| `otel-collector`, `prometheus`, `loki`, `grafana` | — | profile `observability` (A) | Self-hosted observability |

### 3.5 CI steps

| Step | Status |
|---|---|
| Lint, type-check, architecture contracts, tests, dependency audit | K |
| Licence check, secret scan, docs cross-reference check | A |
| Image build ("push and deploy arrive in P7") | C (wording) |

### 3.6 Scripts and documents

`tools/` is new (licence check, secret scan, docs check). Document changes are listed in §3.1; ID and section numbers were kept, new IDs added: BIZ-13, NF-15, FR-PAY-09, FR-PAY-10, REL-01..07, OQ-10..13 (requirements); RULE-LG1..LG6, MSG-30, MSG-31, AT-34..37 (specification); ADR-021, ADR-022 (architecture); W1.16 (plan); B-001.. (build plan); RO-01.. (open items).

## 4. Hackathon references

Command used:

```bash
git grep -n -i -E 'hackathon|tech4bharat|finale|prod-demo|\bR[012]\b|janai|caf[eé] operator|free[- ]tier|demo\b|mock\b|team track|track [A-D]\b' -- ':!docs' ':!uv.lock'
```

Result: **no matches** in code, config, tests, CI or compose.

In `docs/`, the same pattern matches only: change-log rows and "Replaces" lines; the retired-ID note; "formerly JanAI Café operator" in glossaries; the problem statement cited as evidence (PS); the IP task about hackathon-period work (LEG-01, OQ-09, B-106), which is current work; the historical Appendix A of `04-implementation-plan.md`; and false positives (`RULE-R1`/`RULE-R2`, "Cloudflare R2" in the list of replaced dependencies).

## 5. Not done in this change

Everything still open is in [`review-open-items.md`](review-open-items.md) with a build-plan task, mainly: `docker compose up` on real machines (RO-06, RO-07); decisions RO-01 to RO-05; PostGIS adapter (RO-14); hosted adapters as optional extras (RO-15); storage wiring and the S3 adapter (RO-16); anchoring job and `audit-verify` integration (RO-17).
