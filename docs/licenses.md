# Handel Network — Licences

| | |
|---|---|
| **Version** | 1.1 |
| **Date** | 2026-11-28 |
| **Policy source** | Build-own policy (BIZ-13, ADR-021) |
| **Enforced by** | `tools/check_licenses.py` in `make check` and CI |

Every dependency, separately run service and model Handel uses, with its licence. Update this file in the same pull request that adds or changes one.

## 1. Policy

| Kind | Allowed | Notes |
|---|---|---|
| **Python packages imported by Handel** | MIT, BSD (2- and 3-clause), Apache-2.0, ISC, PSF-2.0, MPL-2.0 (file-level copyleft: changes to MPL files are shared), Unlicense, 0BSD, LGPL (dynamically linked only) | GPL and AGPL are **never** imported. Unknown licences fail the check until reviewed. |
| **Separately run services** | Any OSI licence, including GPL and AGPL, **only unmodified and run as a separate process or container**, talked to over a network protocol | Obligations below. If Handel ever modifies an AGPL service, its source must be offered to users of that service; don't modify them. |
| **Model weights** | Only weights whose licence allows commercial use in Handel's context | Record the licence, any usage limits (user counts, attribution, acceptable-use terms) and the model card link before use. |
| **Data** | Only data whose licence allows Handel's use | OpenStreetMap data is ODbL: attribution required; share-alike applies to derived databases that are publicly used. Check before building routing (OQ-12). |
| **Hosted services (relaxations)** | Only those listed as REL-01 to REL-07 | Governed by terms of service, not licences; see `external-dependencies.md`. |

## 2. Separately run services

| Service | Role | Licence | Status | Obligations and checks |
|---|---|---|---|---|
| PostgreSQL 16 | Main database | PostgreSQL Licence (permissive) | In use | None beyond notice |
| PostGIS | Distance and service areas inside Postgres | GPL-2.0-or-later | In the compose image; used from W1.1 | Runs inside the database server, unmodified; Handel talks to it only through SQL. Keep it unmodified. |
| MinIO (optional `s3` profile) | Self-hosted S3-compatible storage | AGPL-3.0 | Optional; filesystem storage is the default | Run unmodified as a separate service. **Check** how current MinIO community releases are distributed and whether the pinned image is still published before relying on it; alternatives to evaluate: SeaweedFS (Apache-2.0), Garage (AGPL-3.0). |
| Ollama (optional `models` profile) | OpenAI-compatible model server for development | MIT | Optional | Weights have their own licences (§3). |
| vLLM (candidate) | Production model server | Apache-2.0 | Candidate (build plan §7) | — |
| OpenTelemetry Collector (contrib) | Receives traces, metrics, logs | Apache-2.0 | Optional `observability` profile | — |
| Prometheus | Metrics | Apache-2.0 | Optional `observability` profile | — |
| Grafana | Dashboards | AGPL-3.0 | Optional `observability` profile | Run unmodified as a separate service. |
| Loki | Logs | AGPL-3.0 | Optional `observability` profile | Run unmodified as a separate service. |
| Caddy | Reverse proxy, TLS | Apache-2.0 | Planned (Ph0 hosting) | — |
| Tesseract OCR (candidate) | Own OCR engine behind the `ocr` port | Apache-2.0 | Candidate (W1.7) | Language data files have their own licences; check before use. |
| OSRM (candidate) | Self-hosted road routing on OpenStreetMap data | BSD-2-Clause | Later (after W1.1) | OSM data is ODbL (§1). |
| Base image `python:3.12-slim` | Container base | PSF-2.0 for Python; Debian packages under their own licences | In use | Image scanning is a later hardening step. |
| `uv` (copied into the build stage) | Build tool | MIT / Apache-2.0 | Build only | Not in the runtime image. |

Compose image tags were pinned without being pulled here (no Docker on the machine that made this change). **Check** each tag exists and still matches its licence before first use (`review-open-items.md`).

## 3. Model weights

No model weights are in use yet. The self-hosted model spike (build plan §7) fills this table. For each candidate, read the licence on the model card and record it here **before** running it on pilot data.

| Model | Task family | Licence | Usage limits | Model card | Status |
|---|---|---|---|---|---|
| Open-weight LLM candidates (families to compare in the spike) | understanding, extraction, writing | To check per model and size: some families publish Apache-2.0 weights, others use custom community licences with usage limits | To check | To record | Spike |
| AI4Bharat IndicConformer (ASR) | STT | To check on the model card | To check | To record | Spike |
| Indic TTS candidates | TTS | To check per model | To check | To record | Spike |

## 4. Python dependencies

Generated from the locked environment with `tools/check_licenses.py` (2026-11-28). "Runtime" means installed in the production image; "selfhosted extra" is installed with `uv sync --extra selfhosted`; everything else is development and CI only.

| Package | Version | Licence | Used in |
|---|---|---|---|
| alembic | 1.20.1 | MIT | runtime |
| annotated-doc | 0.0.7 | MIT | runtime |
| annotated-types | 0.8.0 | MIT | runtime |
| anyio | 4.16.0 | MIT | runtime |
| ast_serialize | 0.13.1 | MIT | development and CI |
| asyncpg | 0.32.0 | APACHE-2.0 | runtime |
| boolean.py | 5.0 | BSD-2-CLAUSE | development and CI |
| CacheControl | 0.15.0 | APACHE-2.0 | development and CI |
| certifi | 2026.10.23 | MPL-2.0 | selfhosted extra |
| charset-normalizer | 3.5.2 | MIT | development and CI |
| click | 8.5.1 | BSD-3-CLAUSE | runtime |
| coverage | 7.17.3 | APACHE-2.0 | development and CI |
| cyclonedx-python-lib | 11.12.0 | APACHE-2.0 | development and CI |
| defusedxml | 0.7.1 | PSF-2.0 | development and CI |
| fastapi | 0.165.0 | MIT | runtime |
| filelock | 4.2.12 | MIT | development and CI |
| greenlet | 3.5.6 | MIT / PSF-2.0 | runtime |
| grimp | 3.20 | BSD-2-CLAUSE | development and CI |
| h11 | 0.16.0 | MIT | runtime |
| httpcore | 1.0.9 | BSD-3-CLAUSE | selfhosted extra |
| httptools | 0.9.0 | MIT | runtime |
| httpx | 0.28.1 | BSD-3-CLAUSE | selfhosted extra |
| hypothesis | 6.170.15 | MPL-2.0 | development and CI |
| idna | 3.20 | BSD-3-CLAUSE | runtime |
| import-linter | 2.17 | BSD-2-CLAUSE | development and CI |
| iniconfig | 2.3.1 | MIT | development and CI |
| librt | 0.17.0 | MIT | development and CI |
| license-expression | 30.4.4 | APACHE-2.0 | development and CI |
| Mako | 1.4.3 | MIT | runtime |
| markdown-it-py | 4.3.0 | MIT | development and CI |
| MarkupSafe | 3.0.4 | BSD-3-CLAUSE | runtime |
| mdurl | 0.1.2 | MIT | development and CI |
| msgpack | 1.2.4 | APACHE-2.0 | development and CI |
| mypy | 2.4.1 | MIT | development and CI |
| mypy_extensions | 1.2.0 | MIT | development and CI |
| opentelemetry-api | 1.45.2 | APACHE-2.0 | runtime |
| packageurl-python | 0.17.6 | MIT | development and CI |
| packaging | 26.3 | APACHE-2.0 / BSD-2-CLAUSE | development and CI |
| pathspec | 1.1.1 | MPL-2.0 | development and CI |
| pip | 26.3 | MIT | development and CI |
| pip-requirements-parser | 32.0.1 | MIT | development and CI |
| pip_api | 0.0.35 | APACHE-2.0 | development and CI |
| pip_audit | 2.10.1 | APACHE-2.0 | development and CI |
| platformdirs | 4.14.7 | MIT | development and CI |
| pluggy | 1.7.0 | MIT | development and CI |
| py-serializable | 2.2.0 | APACHE-2.0 | development and CI |
| pydantic | 2.14.4 | MIT | runtime |
| pydantic-settings | 2.16.3 | MIT | runtime |
| pydantic_core | 2.50.5 | MIT | runtime |
| Pygments | 2.21.0 | BSD-2-CLAUSE | development and CI |
| pyparsing | 3.3.3 | MIT | development and CI |
| pytest | 9.2.0 | MIT | development and CI |
| pytest-asyncio | 1.5.0 | APACHE-2.0 | development and CI |
| pytest-cov | 7.1.0 | MIT | development and CI |
| python-dotenv | 1.2.4 | BSD-3-CLAUSE | runtime |
| PyYAML | 6.0.3 | MIT | runtime |
| requests | 2.34.2 | APACHE-2.0 | development and CI |
| rich | 15.0.0 | MIT | development and CI |
| ruff | 0.17.5 | MIT | development and CI |
| sortedcontainers | 2.4.0 | APACHE-2.0 | development and CI |
| SQLAlchemy | 2.1.9 | MIT | runtime |
| starlette | 1.10.0 | BSD-3-CLAUSE | runtime |
| tomli | 2.5.0 | MIT | development and CI |
| tomli_w | 1.2.0 | MIT | development and CI |
| typing-inspection | 0.4.5 | MIT | runtime |
| typing_extensions | 4.16.0 | PSF-2.0 | runtime |
| tzdata | 2026.6 | APACHE-2.0 | runtime |
| urllib3 | 2.8.0 | MIT | development and CI |
| uvicorn | 0.54.0 | BSD-3-CLAUSE | runtime |
| uvloop | 0.23.0 | MIT | runtime |
| watchfiles | 1.3.0 | MIT | runtime |
| websockets | 17.4 | BSD-3-CLAUSE | runtime |
