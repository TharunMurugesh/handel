# Handel Network — Implementation Plan

| | |
|---|---|
| **Product** | Handel Network |
| **Version** | 1.1 |
| **Date** | 2026-11-28 |
| **Implements** | [`03-architecture.md`](03-architecture.md) v1.1 · [`02-specification.md`](02-specification.md) v1.1 · [`01-requirements.md`](01-requirements.md) v1.1 |
| **Task-level plan** | [`05-build-plan.md`](05-build-plan.md): epics, tasks with acceptance tests and estimates, sprints, critical path |
| **Replaces** | v0.2 (hackathon plan P0–P9 with R0/R1/R2 releases and a 27 Dec finale) |

### Change log

| Version | Changes |
|---|---|
| 0.1 – 0.2 | Hackathon plan: phases P0–P9, PC (phone calls), team tracks A–D, R0/R1/R2 releases |
| **1.0** | **Business plan.** Phases Ph0–Ph4 with gates. Completed hackathon phases P0–P2 kept as history (Appendix A, renamed H0–H2). Old P3–P9 work redistributed into Ph0 and Ph1; phone calls moved to Ph2 behind a measured go/no-go (V-01). Every review fix V-01 to V-25 scheduled (§9). |
| **1.1** | **Build-own policy** (BIZ-13, ADR-021). W1.6 becomes the own ledger with direct payments and the own escrow simulator (partner escrow only under REL-01); W1.7 own verification; W1.9 own transporter network; W1.12 self-hosted observability. New W1.16 self-hosted model evaluation. Status updated for the v1.1 cleanup. Task-level detail moved to `05-build-plan.md`. |

---

## 1. How to use this plan

- Work runs in **five phases (Ph0–Ph4)**. Each phase is split into **workstreams**, and ends with a **gate**: automated tests plus real-world evidence that must pass before the phase is done.
- Workstreams inside a phase can run in parallel once their dependencies are met.
- **Nothing in a later phase may break an earlier gate.** Every gate's automated tests stay in CI.
- Each workstream lists the spec modules (M-xx), acceptance scenarios (AT-xx), metrics (Q-xx, KPI-xx) and review fixes (V-xx) it delivers, so progress maps back to the requirements.
- Tasks, estimates, owners' roles and sprint layout are in [`05-build-plan.md`](05-build-plan.md). This file keeps the phases, gates and status.
- Dates are **targets**, not deadlines. If a phase slips, cut Shoulds first (§7), never a Must or a safety item.

## 2. Status at 28 Nov 2026

| Area | State |
|---|---|
| Scaffold, CI, fixtures, ports with fakes (H0) | **Done**, except running Compose on two machines and creating external accounts |
| Build-own cleanup (v1.1) | **Done**: settings split into core and relaxations with fail-fast checks; feature flags; new ports (payments, otp, notify, geo, ocr, anchor) with fakes; own ledger rules and Postgres ledger (migration 0003); own escrow simulator and direct mode; own geo, anchors and file storage; self-hosted LLM and speech adapter stubs; licence check, secret scan and vendor-SDK contracts in CI; offline compose. See `cleanup-report.md` |
| Deterministic core (H1): money, landed cost, ranking, bidding, purchase state machine, policy gate | **Done**; 100% branch coverage on `handel/domain`. Open: Q-03 cases re-derived by a second person |
| Durable runtime (H2): queue, outbox, timers, audit chain, consent gate, RLS, encrypted phones | **Done**; crash test passing |
| Award terms digest (part of V-08) | **Done** in `policy/gate.py`; to be extended to the full RULE-A2 field set |
| Application layer (use cases), channel adapters, LLM gateway | Not started |
| Docs | v1.1 (build-own policy) |

## 3. Phases at a glance

| Phase | Target window | Theme | Gate (summary) |
|---|---|---|---|
| **Ph0 Foundation** | Dec 2026 – Feb 2027 | Company and IP; review fixes; buyer agent (buy loop and quoting) on Telegram; pilot at one unit | 4 weeks of real purchases and costed quotes at the pilot unit; AT-01 to AT-04, AT-06 to AT-10, AT-12, AT-13, AT-20 to AT-23, AT-34 |
| **Ph1 Cluster MVP** | Mar – Jun 2027 | Catalogue, requests and bids, seller agent, orders, own ledger with direct payments, own verification, own transporter network, disputes, web app, managed hosting | 20–30 active units in one cluster; first orders completed and reconciled in the own ledger; AT-05, AT-11, AT-24 to AT-29, AT-31 to AT-33, AT-35 to AT-37 |
| **Ph2 Gigs and trust** | Jul – Oct 2027 | Gigs, scores, pooling, logistics booking, phone calls | Completed gigs with milestone releases; scores live; AT-14, AT-15, AT-17 to AT-19, AT-30 |
| **Ph3 Scale** | Nov 2027 → | More clusters and categories, benchmarks, finance partners, ONDC | Second cluster at density |
| **Ph4 Cross-border** | Later | Cross-border payments via an authorised partner | First cross-border order |

**Founder bandwidth:** placements run Jun–Jul 2027, which overlaps the end of Ph1. Decide before Ph1 starts who leads Ph1's final weeks and whether any founder goes full-time (overview §6, LEG-01).

## 4. Ph0 — Foundation

**Goal:** a legally clean company, a hardened core, and a buyer agent that one real factory uses every day for buying and quoting.

### W0.1 Company and IP · LEG-01
- [ ] Read the hackathon organisers' published IP terms; record the position of work created during the event (OQ-09).
- [ ] Founders' agreement: equity, roles, vesting, IP assignment of all existing code (Handel; any DocuWing code reused).
- [ ] Incorporate a private limited company; DPIIT Startup India recognition.
- [ ] Repository ownership moved to the company's GitHub organisation.

### W0.2 Review fixes in existing code · V-04 to V-08, V-10, V-12, V-14 to V-16, V-20, V-21
- [ ] `domain/rules/extraction_checks.py`: RULE-V1 to RULE-V5 with Indian number normalisation; property tests; adversarial set **T-7** (V-04 to V-06).
- [ ] Perception boundary: planner and intent classifier take structured fields only; injection fixtures (V-07, SEC-12).
- [ ] Extend the award digest to the RULE-A2 field set (fulfilment mode, inspection terms, validity, shortlist version); approvals expire and are single-use (V-08).
- [ ] Authenticated intents: limit, supplier, mode, margin, cancel, pause need verified confirmation; raising a limit needs `EXCEED_LIMIT` approval (V-10).
- [ ] Signed relay tags bound to (case, supplier); `sender_unverified` flag on quotes (V-12).
- [ ] Migration: `FORCE ROW LEVEL SECURITY`; app connects as non-owner; `network_reader` role scaffold; isolation test over every table (V-14).
- [ ] Audit anchors: `ports/anchor.py`, S3 object-lock adapter, scheduled anchoring job, `audit-verify` checks anchors (V-15).
- [ ] PII vault with per-person keys; erasure destroys the key; chain still verifies (V-16).
- [ ] Award IDs and idempotent confirmations; replay the H2 crash test against awards (V-20).
- [ ] `LISTEN/NOTIFY` wake-ups with backoff polling (V-21).

### W0.3 Buy loop over Telegram · M-01 to M-05, M-07, M-12, M-16 (old P3)
- [ ] Telegram adapter (long polling, then webhook): text, buttons ≤ 4, callbacks, deep links with signed short codes; rate limits.
- [ ] Relay adapter with signed tags; forwarded-reply matching.
- [ ] Templates MSG-00 to MSG-09 (MSG-01 lists processors from configuration, V-19).
- [ ] Use cases: onboarding (unit, owner, PIN, suppliers, consent), intake, sourcing with T1/T2/deadline timers, quote ingest, landed cost, shortlist, approval, award, supplier confirm, case plan and timeline.
- [ ] Planner v0 (rules only, allowed actions from the state machine, policy gate on every action).
- [ ] Read-only case page (Jinja2).

### W0.4 Perception · M-02, M-04, AI-01 to AI-04 (old P4, without calls)
- [ ] Claude gateway: per-task model and effort **per environment**, structured outputs, prompt caching, refusals, response cache, spend caps, `model_call` with case type (V-25 groundwork).
- [ ] Sarvam STT for voice notes, TTS for decision prompts, translate for templates; caches.
- [ ] Vision extraction for quote photos with per-field confidence and source spans; extraction checks applied.
- [ ] Intent classification for owner speech (spec §5.2), including authenticated intents.
- [ ] Prompts as files; eval harness with T-1, T-2, T-7 and pilot data; results committed.

### W0.5 Quoting side · M-01, M-11 (old P6, quoting part)
- [ ] Rate builder RULE-R1 to RULE-R6 with **energy vs fixed power charges** (V-24); bill reader (AI-09).
- [ ] Process-time model RULE-T1 to RULE-T5 with versioned tables (V-24).
- [ ] Costing RULE-C1 to RULE-C7; MSG-10 loss warning; floor and target.
- [ ] Drawing reader (AI-05) producing process-time inputs for owner confirmation.
- [ ] Quote export as PDF and editable spreadsheet (FR-QUO-11).
- [ ] Datasets T-3 (enquiries) and T-4 (hand-worked cost sheets), plus pilot jobs.

### W0.6 Privacy and operations basics · M-13, M-14 (old P7, partial)
- [ ] STOP, DELETE, "what do you have about me"; erasure job with crypto-shredding; correction; grievance contact.
- [ ] Retention jobs (DT-10); observability PII scrubber with a sink test (V-19).
- [ ] M-14 owner metrics and KPI-01 to KPI-03, KPI-08.
- [ ] Ph0 hosting (architecture §11.1): one VM in an Indian region, Postgres + PostGIS, object storage, Caddy, webhook mode; staging environment.
- [ ] Observability: traces, Sentry, alerts from §12.3 that apply to Ph0.

### W0.7 Pilot and evidence · EVD-01 to EVD-05
- [ ] `00-evidence.md` filled with the online grievance cases and desk research, graded and anonymised (V-02).
- [ ] Pilot consent signed; relationship disclosed (V-03).
- [ ] Pilot unit onboarded with its real suppliers; rate builder from its real bills.
- [ ] Four weeks of real purchases and enquiries through Handel; ground truth labelled for Q-01, Q-02, Q-05, Q-06.

**Ph0 gate**
- [ ] W0.1 complete (company, founders' agreement, IP cleared).
- [ ] AT-01 to AT-04, AT-06 to AT-10, AT-12, AT-13, AT-20 to AT-23 and AT-34 pass on staging.
- [ ] Q-01, Q-02, Q-03 (second person verified), Q-05, Q-10 measured and committed.
- [ ] Pilot: at least 4 weeks of use; KPI-01 (verified savings) and KPI-02 (owner time) reported from real cases.
- [ ] Cost per completed purchase and per costed quote known (KPI-08).
- [ ] Every review fix scheduled for Ph0 in §9 is done or has a written exception.

## 5. Ph1 — Cluster MVP

**Goal:** one industrial cluster trades through Handel: buyers find nearby verified sellers, post requests, order with escrow, and resolve problems.

| Workstream | Builds | Spec | Key gate items |
|---|---|---|---|
| **W1.1 Catalogue** | Categories as configuration; listings with price slabs; listing reader (AI-11); search with PostGIS distance; fulfilment options and totals | M-17, RULE-G1 to RULE-G4 | AT-24; Q-11 |
| **W1.2 Requests and bids** | Open requests; matching by category, area and score; sealed all-inclusive bids; deadline shortlist | M-18 | AT-25 |
| **W1.3 Optimality and bidding** | RULE-O1 to RULE-O5 with buyer weights; bidding rounds with rank-band feedback; relationship mode; bid page | M-06, M-07 | AT-05, AT-29; fee-free ranking architecture test |
| **W1.4 Seller agent** | Rate cards; limits; auto-bid; deals; order management | M-19, M-09 | AT-26 |
| **W1.5 Orders and fulfilment** | Order states; delivery, pickup and own-vehicle; loading slots; proof of delivery; seller invoices | M-20 | Order state table tests |
| **W1.6 Own ledger and payments** | Own ledger wired into orders (`ports/payments.py`, migration 0003); direct payments with proof upload and seller confirmation (MSG-30, MSG-31); own escrow simulator for staging; release rules, fee schedule and fee invoices; reconciliation job; payout details with step-up and cooling-off. A licensed partner adapter only if REL-01 volume justifies it (OQ-03) | M-23, RULE-E1 to RULE-E6, RULE-FEE1 to RULE-FEE4, RULE-LG1 to RULE-LG6 | AT-27 (simulator), AT-32, AT-35; money crash test: 0 double releases |
| **W1.7 Own verification** | GSTIN/PAN format and checksum; document upload read by own OCR; cross-matching; operator review queue; manual portal checks within terms (OQ-13); verification levels; fraud holds; withdrawal tracking | M-22 (verification) | AT-31 (new label), AT-36; held-account tests |
| **W1.8 Disputes** | Dispute cases, evidence, deadlines, desk console, escrow outcomes | M-26 | AT-28 |
| **W1.9 Own transporter network** | Transporters onboard as units; freight requests through M-18; best freight bid in delivery totals; fixed booking fee shown | M-24, M-18 | AT-37; delivery totals tests |
| **W1.10 Referral** | Capacity referral with drawing redaction (AI-12) and owner preview | M-15 | AT-11; Q-12 |
| **W1.11 Web app and accounts** | HTMX web app; phone OTP login; roles, locations; operator and operations consoles | M-27, §5.7 | Android Go page-weight check; CSRF and session tests |
| **W1.12 Hosting and reliability** | Managed Postgres + PostGIS and container hosting in an Indian region (REL-06); self-hosted object storage and observability (OTel, Prometheus, Loki, Grafana); secrets store; PITR and restore drill; SLO dashboards and alerts; feature flags; kill switches | Arch §11, §12 | NFS-13 SLOs met for 30 days before gate |
| **W1.13 Legal and pricing** | Terms of use, buyer and seller terms, dispute policy, privacy notice reviewed by counsel; CA sets up tax handling; fee schedule published | LEG-02, LEG-04 to LEG-06, LEG-08 | All signed off before the first paid order |
| **W1.14 Cluster launch** | Association partnership; local operators recruited; 20 owner and 10 supplier interviews; sample catalogue labelled "Sample" | EVD-06, A-19 | KPI-09 cluster density reported |
| **W1.15 Model routing** | Eval comparison of Haiku, Sonnet and Opus per task; cheapest model meeting each target configured | Arch §7.2 (V-25) | Q-14 below the NFS-16 line |
| **W1.16 Self-hosted model evaluation** | Spike and eval gate for open-weight LLMs and Indic ASR/TTS (build plan §7): licences, GPU sizing (OQ-10, OQ-11), switch task families that pass | Arch §7.2, §7.3 (REL-02, REL-03) | Go/no-go recorded per task family with numbers |

**Ph1 gate**
- [ ] 20–30 active units in one cluster; at least 50 completed orders recorded and reconciled in the own ledger (direct payments, or escrow if a REL-01 partner is live) without manual correction.
- [ ] AT-05, AT-11, AT-24 to AT-29, AT-31 to AT-33 and AT-35 to AT-37 pass on staging and on production with test units.
- [ ] Zero unreconciled ledger entries older than 24 hours for 30 days.
- [ ] Legal and tax sign-offs recorded.
- [ ] KPI-01, KPI-04, KPI-05, KPI-07, KPI-08 and KPI-09 reported.

## 6. Ph2 to Ph4

### Ph2 — Gigs and trust
- **W2.1 Gigs** (M-21): post, spec confirmation, redaction, verified-capability matching, bids, milestones, first-piece approval, milestone releases. *AT-30.*
- **W2.2 Scores** (M-22): score entries from orders, disputes and withdrawals; score views with explanations; score disputes; re-verification schedule. *AT-31 re-run with history.*
- **W2.3 Pooling** (M-10) and **freight requests** (M-03). *AT-14, AT-15.*
- **W2.4 Logistics booking and tracking** (M-24).
- **W2.5 Phone calls** (§5.6): spike first (time-to-first-audio p90 ≤ 2 s, DTMF delivery, cost per minute); go/no-go recorded here; then voice service, call scripts, guard with commitment-phrase check, PIN with per-owner lockout, DTMF scrubbing; telephony provider's written confirmation before calling non-team numbers (LEG-07). *AT-17 to AT-19.*
- **Gate:** completed gigs with milestone releases; scores live for units with ≥ 5 transactions; call go/no-go decided with numbers.

### Ph3 — Scale
- Second and third clusters; more categories by configuration; benchmarks under DT-08 (M-08); finance partners (M-25); combined and return loads; split gigs; ONDC connection as an extra channel; worker pools and read replicas (arch §11.3).
- **Gate:** second cluster reaches the density target; KPIs tracked per cluster.

### Ph4 — Cross-border
- Partner authorised for cross-border payment aggregation; export documents handled by the parties; first cross-border orders.

## 7. If time runs short
1. In any phase, cut **Shoulds** before Musts, and record the reason here.
2. In Ph1, cut in this order: promoted listings (never needed) → logistics quotes (sellers state delivery price) → automatic bids (seller confirms each bid with one tap) → deals.
3. In Ph2, phone calls move to Ph3 first.
4. **Never cut:** rules-engine tests, policy gate, terms-hash approvals, extraction checks, consent and erasure, escrow reconciliation, tenant isolation tests, audit anchoring, sample labels, committed eval results.

## 8. Ways of working

- **Branching:** short-lived feature branches; PR into `main`; one reviewer who didn't write it. `main` is always deployable.
- **Definition of done for a PR:** tests added, CI green, no new `mypy` errors, new outbound actions go through the policy gate, new money paths have idempotency and reconciliation coverage, new data fields are classified for retention and PII.
- **No live API calls in CI.** New model, speech or partner behaviour is recorded once into fixtures or sandboxes, then replayed.
- **Gate review:** the team runs the gate checklist together and ticks it in this file. A gate with one failing item is not passed.
- **Prompt or model changes** need an eval run first; results committed with the change.
- **Small, frequent commits** so history shows how the system was built.

## 9. Review fixes schedule

Full findings: [`review-fixes.md`](review-fixes.md).

| Fix | What | Where specified | Phase |
|---|---|---|---|
| V-01 | Calls behind a measured go/no-go | Spec §5.6, arch §6.2 | Ph2 |
| V-02 | Evidence register with online cases | `00-evidence.md`, EVD-01, EVD-02 | Ph0 |
| V-03 | Pilot unit | EVD-03 | Ph0 |
| V-04 to V-06 | Extraction checks | Spec §8.10, SEC-01 | Ph0 |
| V-07 | Injection resistance | RULE-V6, SEC-12 | Ph0 |
| V-08 | Terms-hash approvals | RULE-A2, SEC-02 | Ph0 |
| V-09 | Step-up PIN | SEC-03, M-07 | Ph1 |
| V-10 | Authenticated intents | SEC-04, spec §5.2 | Ph0 |
| V-11 | Per-owner PIN lockout, DTMF scrubbing | SEC-05, arch §6.2 | Ph2 |
| V-12 | Relay honesty, signed tags | SEC-06, M-04, M-16 | Ph0 |
| V-13 | Commitment-phrase guard | SEC-07, arch §6.2 | Ph2 |
| V-14 | FORCE RLS, narrow cross-unit role | SEC-08, arch §5 | Ph0 |
| V-15 | External audit anchors | SEC-09, ADR-010 | Ph0 |
| V-16 | Crypto-shredding erasure | DT-07, ADR-018 | Ph0 |
| V-17 | Benchmark anonymity | DT-08, M-08 | Ph3 |
| V-18 | Drawing redaction | DT-09, M-15, M-21 | Ph1 |
| V-19 | Every processor named or scrubbed | DT-06, arch §10.3 | Ph0 |
| V-20 | Idempotent awards | SEC-10, RULE-A4 | Ph0 |
| V-21 | LISTEN/NOTIFY idling | Arch §4.1 | Ph0 |
| V-22 | Withdrawal tracking | FR-TRUST-06 | Ph1 |
| V-23 | Rank-band feedback default | SEC-11, RULE-B3 | Ph1 |
| V-24 | Process-time model, tariff split | FR-QUO-09, FR-QUO-10, spec §8.9, RULE-R2 | Ph0 |
| V-25 | Model routing, cost per order | NF-13, arch §7.2 | Ph0 (metering), Ph1 (routing) |

## 10. Risks specific to the build

| Risk | Early warning | Response |
|---|---|---|
| Founders' agreement or IP position delayed | Not signed by end of Dec 2026 | Pause external launch work; continue internal build only |
| Pilot unit uses it only occasionally | < 3 cases a week after week 2 | Sit with the owner; fix the top friction; don't widen scope until usage holds |
| Escrow partner integration harder than expected | Sandbox can't model hold-and-release | Evaluate a second partner in parallel from the start of Ph1 |
| Verification costs too high | Cost per verified unit above budget | Verify only what each level needs; cache; re-check on schedule |
| Cluster doesn't reach density | < 10 active units by mid-Ph1 | Association events, operator incentives, pilot unit's suppliers first |
| Placements overlap Ph1 end | Jun 2027 | Decide leadership and full-time roles before Ph1 starts |

## 11. Open items
- OQ-01 to OQ-09 in [`01-requirements.md`](01-requirements.md) §17.
- Choose `aiogram 3` or `python-telegram-bot` at the start of W0.3.
- Pick the pilot cluster's language for templates and the T-2 recordings at the start of W0.4.

---

## Appendix A — Completed hackathon phases (history)

These phases were built under the hackathon plan (v0.2). They are kept as an engineering record. References to `prod-demo`, R0/R1/R2 and the finale are historical; current environments are in architecture §11.2.

### H0 — Scaffold, CI and accounts (19–22 Nov)

**Goal:** everyone can clone, run and test the project; every external account the build needs exists and its free-tier limits are written down.

**Build**
- Repo layout exactly as architecture §3 (`domain/`, `application/`, `ports/`, `adapters/`, `interfaces/`, `evals/`, `prompts/`).
- Python 3.12 project (`pyproject.toml`, locked dependencies), `ruff`, `mypy --strict` on `domain/` and `application/`, **import-linter contract** (domain imports only stdlib + Pydantic).
- `docker-compose.yml` for local: Postgres 16, MinIO, `api`, `worker`. Alembic initialised with an empty first migration.
- Ports with **in-memory fakes**: `channel`, `speech`, `llm`, `storage`, `clock` (fake clock lets tests jump time for timers).
- **Fixture mode** switch for `llm` and `speech` ports (record once, replay in CI). This is used from day one, not only for the demo.
- GitHub Actions: lint → type-check → import-linter → `pytest` → `pip-audit`.
- `GET /health` on the API; worker heartbeat log line.
- **Accounts** (record limits and date checked in `docs/accounts.md`, no secrets): two Telegram bots via BotFather (staging, prod-demo), **Claude API** (team credits), **Sarvam** (team credits; set workspace data retention), **Vobiz** (KYC, a regular Indian number), Neon, Cloudflare R2, Oracle Cloud Always Free (Indian region), Sentry, Grafana Cloud, Langfuse. Flag any that need a card.
- `.env.example` committed; `.env` git-ignored.

**Gate**
- [ ] Fresh clone → `docker compose up` → `/health` returns 200 on two team machines. *(19 Nov: API + worker + migrations verified against Postgres 18 without Docker; compose itself not yet run: no Docker on the dev machine.)*
- [ ] CI green on `main`; a test PR that imports `sqlalchemy` from `domain/` **fails** import-linter. *(19 Nov: all CI steps pass locally; planted import fails both `lint-imports` and the allow-list test. Not yet run on GitHub Actions.)*
- [ ] `docs/accounts.md` lists every account with its verified free-tier limits. *(Template ready; accounts not created.)*

**Decisions to close in P0** (each blocks a later phase)
| Decision | Needed by | Note |
|---|---|---|
| The **one Indian language** for R1 (spec D-10) | P4 (T-2 recording) | Was to be "chosen by field location"; with no field visits, pick the language the team can speak and label best |
| Pilot **segment and materials** (OQ-05) | P1 (section-weight tables, T-1 content) | Spec examples assume fabrication / MS sheet |
| `aiogram 3` vs `python-telegram-bot` | P3 | Pick one; architecture lists both |
| Confirm with Vobiz that supplier quote calls (regular number, consent at call start) are allowed (spec A-18) | PC calls to anyone outside the team | Ask Vobiz support/compliance in writing |

**Out of scope:** any business logic.

---

### H1 — Deterministic core (21–25 Nov) · Track A

**Goal:** all buy-side numbers and rules exist as pure, fully tested Python, with no I/O. This is where money is calculated, so it is built and proven first.

**Build** (`domain/`)
- `model/`: `Money` (integer paise), `Quantity`, `Weight`, units conversion; entities from spec §9 (Unit, Supplier, Need, Quote, LandedCost, PurchaseCase, Approval).
- `rules/`: sheet weight `L×W×t×7.85`, versioned section-weight table; **landed cost** RULE-L1..L6 returning value + **trace**; **ranking** §8.2 with tie-break and per-position reason; **bidding round** logic RULE-B1..B6 (feedback generator that only receives true facts).
- `cases/purchase.py`: purchase state machine (spec §7.1) as a declarative table: states, transitions, **allowed actions per state**.
- `policy/`: approval gate (award, exceed limit, share data), RULE-B2..B5 checks on outbound bidding messages, owner ceiling (BD-01).
- Explanation renderer: trace → plain-language "why" (NF-09, AI-08 without LLM).

**Gate**
- [x] `domain/rules` at **100% branch coverage**. *(19 Nov: 100% across all of `handel/domain`; enforced in CI by `fail_under = 100`.)*
- [x] Hypothesis properties: landed cost never negative; ranking is stable and total; changing a non-price field never changes the price component; feedback never contains another supplier's name or the ceiling. *(Also: components always add up to the total; longer credit never costs more.)*
- [ ] **Q-03:** 20 hand-worked landed-cost cases (written by someone other than the implementer) all match to the paisa. *(19 Nov: engine matches all 20 cases in `tests/data/q03_landed_cost_cases.json`, but the cases were written by the implementer. Open until a teammate re-derives each one and fills `verified_by`.)*
- [x] **AT-04** passes as a unit-level scenario.
- [x] Table-driven test: every illegal transition and every forbidden action in the purchase state machine is rejected.

**Assumptions made in P1** (not stated in the spec; documented in code, revisit with real quotes):
- GST is applied to `base + charges`; GST on separately hired transport is not modelled yet.
- A quote without a quantity is costed for the need's quantity; missing payment terms are costed as payment on delivery. Both are labelled *assumed*.
- Missing rate, rate unit, freight terms, piece weight (per-piece rates) or ex-yard freight make a quote *not costable*: the application must ask the sender (MSG-04), never guess.
- The 0.5% tie band is anchored on the cheapest quote in the band, so chains of near-ties never merge quotes more than 0.5% apart.
- The bidding guard blocks any message containing a number equal to another supplier's rate or the ceiling, even by coincidence (fails safe).
- Business hours default to Mon–Sat 09:30–18:30 IST; holidays aren't modelled.

**Out of scope:** rate builder and costing rules (P6), pool split and referral match (P6/P8).

---

### H2 — Durable runtime (23–27 Nov) · Track B

**Goal:** events, jobs, messages and timers survive crashes and are processed at least once, with no duplicate sends.

**Build** (`adapters/postgres/`, `interfaces/worker/`)
- Schemas `core`, `cases`, `network`, `privacy`, `ops`; tables from architecture §5 needed for the Buy loop: `unit`, `person`, `channel_identity`, `supplier`, `need`, `purchase_case` (with `version`), `quote`, `landed_cost`, `inbound_event`, `job`, `outbox`, `timer`, `case_event`, `approval`, `consent`, `audit_event`, `model_call`.
- `inbound_event` de-duplicated on `(channel, update_id)`.
- Job queue and outbox claimed with `FOR UPDATE SKIP LOCKED`; retry with backoff; idempotency key per outbound message.
- Timer table + scheduler loop → emits case events.
- **One transaction** for: domain change + `case_event` + new outbox rows.
- `audit_event` append-only with **hash chain**; a verify command.
- Consent-gated dispatcher (refuses sends without consent, except MSG-00/MSG-01).
- Row-level security on `unit_id` for business tables.
- Phone numbers encrypted with `pgcrypto` + keyed hash for lookup.

**Gate**
- [x] **Crash test:** kill the worker (SIGKILL) mid-job 50 times in a loop; afterwards every job is done exactly once and no outbox row is sent twice. *(19 Nov, `tests/integration/test_crash.py`: 400 jobs, 2 worker processes, 50 kills all mid-work. Every run: 400/400 effects exactly once, all jobs done, 400/400 messages sent, none lost. Re-sends across 4 runs: 28 → fixed (lease renewal bug) → 0, 0, 1. The one remaining case is unavoidable with Telegram: a kill after the provider accepts a message but before `sent` commits. The test allows at most one re-send per kill.)*
- [x] Duplicate webhook update → one `inbound_event`.
- [x] Fake clock advanced past a timer → event fires once, even with two workers running. *(Two schedulers on separate connections, 20 timers → 20 jobs.)*
- [x] Tampering with one `audit_event` row is detected by the verify command. *(UPDATE/DELETE are blocked by a trigger; with the trigger disabled, edits and deletions are caught by `python -m handel.interfaces.cli audit-verify`.)*
- [x] A query as unit A cannot read unit B's rows (RLS test). *(Also: can't update or insert B's rows; no unit set → no rows.)*
- [x] Dispatcher refuses an RFQ to a supplier without consent. *(Refusal is audited; MSG-00/MSG-01 exempt; withdrawn consent stops sending.)*
- [x] Migrations upgrade and downgrade cleanly.

**Notes from P2**
- Delivery is at-least-once. Effects are exactly-once (handler writes and `done` share a transaction); outgoing chat messages can repeat only in the narrow crash window above.
- The per-chat rate limit (≈1 msg/s) is per worker process. Two workers could each send to the same chat in the same second; revisit if Telegram returns 429s.
- The `handel_app` role is cluster-wide, so migration downgrade leaves it in place.
- The audit chain is global and serialised by an advisory lock: fine at the expected load (§11.3 of the architecture), a hotspot only far beyond it.

**Out of scope:** real channels; media storage beyond a MinIO smoke test.
