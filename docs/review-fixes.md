# Design Review Fixes (V-01 to V-25)

| | |
|---|---|
| **Review date** | 2026-11-27 (design documents v0.1.3 / v0.3 / v0.2) |
| **Folded into** | Docs v1.0, 2026-11-28; statuses updated with v1.1 |
| **Schedule** | [`04-implementation-plan.md`](04-implementation-plan.md) §9 |

Each finding below states the problem found in the v0.x design, where the v1.0 documents now specify the fix, and its implementation status. Update **Status** as code lands, with the commit and the test that proves it.

| ID | Finding | Fix (where specified) | Status |
|---|---|---|---|
| V-01 | Live phone calls were the riskiest scope item in the first release and meet no requirement on their own | Calls move to Ph2 behind a measured go/no-go (time-to-first-audio p90 ≤ 2 s, cost per minute) — spec §5.6, arch §6.2, ADR-011 | Specified |
| V-02 | No field evidence; online grievance cases gathered but not recorded | Evidence register with grading, terms check and anonymisation — `00-evidence.md`, EVD-01, EVD-02 | Template ready; cases to be entered |
| V-03 | No real pilot unit | Pilot at a fabrication firm with consent and disclosure — EVD-03, plan W0.7 | Specified |
| V-04 | Rules engine trusts LLM-extracted values (misread units or digits give confidently wrong rankings) | Source-span check — RULE-V1, SEC-01 | Specified |
| V-05 | No unit sanity check (₹/ton read as ₹/kg) | Unit detection and plausible bands per category — RULE-V2 | Specified |
| V-06 | No range checks on GST, credit days, rate | Range and history checks — RULE-V3 | Specified |
| V-07 | Injection could change extracted values, and raw text could reach the planner | Structured-fields-only boundary; images always confirmed — RULE-V4, RULE-V6, SEC-12, arch §4.3 | Specified |
| V-08 | Approvals not bound to what was approved | Terms hash with full field set, single-use, expiring — RULE-A2, RULE-A3, SEC-02 | **Partly built:** `award_terms_digest` in `handel/domain/policy/gate.py`; extend fields |
| V-09 | One tap on a shared shop phone can award | Step-up PIN above an owner-set threshold — SEC-03, M-07 | Specified |
| V-10 | State-changing intents (raise limit, add supplier, cancel) unauthenticated on calls | Authenticated intents; raising a limit needs approval — SEC-04, spec §5.2, M-13 | Specified |
| V-11 | PIN lockout per case; PIN digits could reach logs | Per-owner lockout; DTMF scrubbing with a sink test — SEC-05, arch §6.2 | Specified |
| V-12 | Relay mode silently breaks two-sided confirmation; tags copyable | `sender_unverified` label; signed tags bound to case and supplier — SEC-06 | Specified |
| V-13 | Spoken-output guard checks numbers but not commitments | Commitment-phrase block; fixed wording near awards — SEC-07, arch §6.2 | Specified |
| V-14 | RLS can be bypassed by the table owner; cross-unit features need care | `FORCE ROW LEVEL SECURITY`, non-owner app role, `network_reader` views, isolation tests — SEC-08, arch §5 | **Partly built:** RLS enabled with `handel_app` role in migration 0002; add FORCE and the reader role |
| V-15 | Hash chain not tamper-evident against a database admin | Signed write-once anchors on a location Handel controls, with a replica — SEC-09, ADR-010 | **Partly built:** `adapters/anchor/files.py` writes, signs and verifies anchors (`tests/unit/test_build_own_ports.py`); scheduled anchoring job and `audit-verify` integration to do |
| V-16 | DPDP erasure conflicts with the append-only audit log | PII vault with per-person keys (crypto-shredding) — DT-07, ADR-018 | Specified |
| V-17 | Benchmark anonymity at 3 data points too weak | ≥ 5 points from ≥ 3 units, requester excluded, rounded — DT-08 | Specified (Ph3) |
| V-18 | Referred drawings leak the buyer via title blocks | Title-block and metadata removal with preview; spec-only fallback — DT-09, AI-12 | Specified |
| V-19 | Observability processors missing from the notice | All processors listed from configuration, or PII scrubbed before export — DT-06, arch §10.3 | Specified |
| V-20 | Duplicate award messages could create double orders | Award IDs; idempotent confirmations — SEC-10, RULE-A4 | Specified |
| V-21 | Tight polling keeps a managed database awake | `LISTEN/NOTIFY` with backoff polling — arch §4.1 | Specified |
| V-22 | Anchor-and-withdraw bidding goes unpunished | Withdrawals recorded and shown — FR-TRUST-06, RULE-S2 | Specified |
| V-23 | "Price to beat" lets suppliers infer competitors' base rates | Rank band by default; exact figure only by owner opt-in — SEC-11, RULE-B3 | Specified |
| V-24 | No source for machine hours per piece; tariff includes fixed charges | Process-time model; energy vs fixed charge split — FR-QUO-09, FR-QUO-10, spec §8.9, RULE-R2 | Specified |
| V-25 | One expensive model for every task; no cost-per-order metric | Per-task routing by evals; cost per completed order — NF-13, arch §7.2, §7.5 | Specified |
