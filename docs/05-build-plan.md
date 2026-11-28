# Handel Network — Build Plan

| | |
|---|---|
| **Product** | Handel Network |
| **Version** | 1.1 |
| **Date** | 2026-11-28 |
| **Derived from** | [`04-implementation-plan.md`](04-implementation-plan.md) v1.1 (phases, gates) · [`01-requirements.md`](01-requirements.md) · [`02-specification.md`](02-specification.md) · [`03-architecture.md`](03-architecture.md) v1.1 |
| **Related** | [`external-dependencies.md`](external-dependencies.md) · [`licenses.md`](licenses.md) · [`review-open-items.md`](review-open-items.md) · [`cleanup-report.md`](cleanup-report.md) |

This is the task-level plan the team executes from. `04-implementation-plan.md` keeps the phases, gates and status; this file breaks Ph0 and Ph1 into epics and tasks with acceptance tests, estimates and owner roles, and lays out the first two sprints in full.

**Assumptions.** A team of four with one person per role: **core** (domain, rules, use cases), **platform** (database, runtime, hosting, security), **channels/UX** (Telegram, relay, web app), **AI** (perception, evals, self-hosted models). Each sprint is two weeks with about **8 ideal days per person** after meetings and review. Estimates are ideal days; no task is over 2 days. Owner names are left blank on purpose.

---

## 1. Principles and definition of done

**Principles** (from the v1.1 build-own brief and plan §8):
1. **Rules own numbers, policy owns authority**, the LLM only does perception and language, the planner is bound by the state machine, money is integer paise. No task may weaken these.
2. `handel/domain/` stays pure (stdlib + Pydantic) at 100% branch coverage.
3. **Build own first** (BIZ-13): no new outside service without a REL entry in requirements §19 and a row in `external-dependencies.md`. Every outside call goes through a port with an in-memory fake.
4. **Tests first** for any code that changes; **no live external calls in CI**.
5. **Keep IDs and section numbers**; add new ones, never renumber.

**Definition of done for every task:**
- [ ] The acceptance tests named in the task exist and pass; `make check` is green (lint, types, contracts, licences, secrets, docs, tests).
- [ ] New outbound actions go through the policy gate; new money paths are idempotent, recorded in the own ledger and covered by reconciliation.
- [ ] New data fields are classified for retention and personal data.
- [ ] **No new external dependency without a REL entry**; any new package passes the licence check and is recorded in `licenses.md`; any vendor SDK is an optional extra imported only inside its adapter.
- [ ] Docs updated where behaviour changed (IDs cited exist: `tools/check_docs.py`).
- [ ] Reviewed by someone who didn't write it.

## 2. Milestones

| Milestone | Target | Exit criteria |
|---|---|---|
| **MS-0 Clean base** | End of Sprint 1 | v1.1 cleanup verified on two machines (`docker compose up` → `/health/ready` 200); open decisions RO-01 to RO-05 closed; extraction checks RULE-V1 to RULE-V3 merged |
| **MS-1 Hardened core** | End of Sprint 2 | Review fixes V-04 to V-08, V-10, V-12, V-14 to V-16, V-20, V-21 done or with a written exception; text buy loop runs end to end on fakes (AT-01 text, AT-02, AT-04, AT-06, AT-07, AT-08) |
| **MS-2 Pilot-ready** | End of Sprint 4 | Voice and photo perception on the hosted adapters with fixtures; quoting side (rate builder, process time, costing); privacy basics; Ph0 hosting; AT-09, AT-10, AT-12, AT-20 to AT-23, AT-34 pass on staging |
| **MS-3 Ph0 gate** | End of Sprint 6 (Feb 2027) | The Ph0 gate in `04-implementation-plan.md` §4: company and IP, four weeks of pilot use, Q-01/Q-02/Q-03/Q-05/Q-10 measured, KPI-01/02/08 reported |
| **MS-4 Ph1 gate** | Jun 2027 | The Ph1 gate in `04-implementation-plan.md` §5: 20–30 active units, 50 orders reconciled in the own ledger, AT-05, AT-11, AT-24 to AT-29, AT-31 to AT-33, AT-35 to AT-37 |

## 3. Epics

| Epic | Workstream | Phase | Scope | Tasks |
|---|---|---|---|---|
| **E-CLEAN** Cleanup follow-ups | v1.1 | Ph0 | Close open items from the cleanup; verify on real machines | B-001 to B-010 |
| **E-FIX** Review fixes | W0.2 | Ph0 | V-04 to V-08, V-10, V-12, V-14 to V-16, V-20, V-21 | B-011 to B-025 |
| **E-LEDGER** Own ledger | W0.2 / W1.6 | Ph0–Ph1 | Ledger wiring, reconciliation, release and fee rules on the ledger, audit | B-031 to B-036, B-160 to B-164 |
| **E-BUY** Buy loop | W0.3 | Ph0 | Telegram text, relay, templates, use cases, planner v0, case page | B-041 to B-054 |
| **E-PERC** Perception | W0.4 | Ph0 | Model gateway, hosted adapters, prompts, voice, photos, evals | B-061 to B-068 |
| **E-QUOTE** Quoting | W0.5 | Ph0 | Rate builder, process time, costing, readers, exports, datasets | B-076 to B-083 |
| **E-PRIV** Privacy and ops | W0.6 | Ph0 | Rights, retention, scrubber, metrics, Ph0 hosting, alerts | B-091 to B-099 |
| **E-PILOT** Pilot and evidence | W0.7 | Ph0 | Evidence register, pilot consent, onboarding, four weeks of use | B-101 to B-105 |
| **E-CO** Company and IP | W0.1 | Ph0 | IP terms, founders' agreement, incorporation, repo ownership | B-106 to B-109 |
| **E-OTP** OTP and login | new (REL-05) | Ph0–Ph1 | Own codes, Telegram-identity login, email magic link, SMS fallback | B-111 to B-115 |
| **E-OBS** Self-hosted observability | new (W0.6 / W1.12) | Ph0–Ph1 | OTel instrumentation, collector, dashboards as code, alert rules | B-116 to B-119 |
| **E-CAT** Catalogue | W1.1 | Ph1 | Categories as configuration, listings, PostGIS search, fulfilment totals | B-130 to B-133 (first slice) |
| **E-VER** Own verification | W1.7 | Ph1 | Checksums, documents with own OCR, cross-matching, operator queue, levels, holds | B-140 to B-146 |
| **E-TRN** Own transporter network | W1.9 | Ph1 | Transporters as units, freight requests via M-18, best bid in totals | B-150 to B-153 |
| **E-MODEL** Self-hosted model evaluation | W1.16 | Ph0–Ph1 | Spike, licences, hardware, evals, go/no-go per task family | B-170 to B-177 |
| W1.2 Requests and bids, W1.3 Optimality and bidding, W1.4 Seller agent, W1.5 Orders and fulfilment, W1.8 Disputes, W1.10 Referral, W1.11 Web app and accounts, W1.12 Hosting and reliability, W1.13 Legal and pricing, W1.14 Cluster launch, W1.15 Model routing | as named | Ph1 | Scope as in `04-implementation-plan.md` §5 | Decomposed into tasks in the sprint before each starts |

## 4. Tasks

Columns: **Est** in ideal days; **Role** = suggested owner role. Test files and names are the ones to write; a task is done when they pass.

### E-CLEAN — Cleanup follow-ups

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-001 | Decide RO-01 (AT-23 is a call scenario in the Ph0 gate); update spec §15/§16 and plan gates | RO-01, AT-23, SEC-04 | — | `tools/check_docs.py` passes; gates in spec §16 and plan §3/§4 agree | 0.5 | core |
| B-002 | Decide RO-02 (SEC-05 lockout phase and "per user"); update req, arch §6.2/§9, plan W2.5 | RO-02, SEC-03, SEC-05 | — | Docs check passes; SEC-05 wording identical in all three docs | 0.5 | AI |
| B-003 | Decide RO-03/RO-04: fees and disputes on direct-payment orders; reword FR-PAY-05, RULE-FEE4; outline the unprotected-order dispute policy | RO-03, RO-04, FR-PAY-05, FR-DSP-03, LEG-06 | — | Docs check passes; AT-28 has a direct-order variant in spec §15 | 1 | core |
| B-004 | Define datasets T-1 to T-9 in spec §14 (contents, size, maker, labelling rules, location) | RO-05, EVD-04 | — | Docs check passes with the T-n allow-list entries removed from `tools/check_docs.py` | 1 | AI |
| B-005 | Verify compose image tags and run `docker compose up` on two machines; add `make smoke` | RO-06, RO-07, NF-15, AT-34 | — | `tools/smoke_compose.sh` exits 0 on two machines (`/health/ready` = 200, worker heartbeat `db=ok`); results recorded in `cleanup-report.md` | 1 | platform |
| B-006 | Choose the self-hosted S3-compatible server (MinIO or an alternative) after the licence and distribution check | RO-08, REL-06 | — | `licenses.md` §2 row updated with the decision and date | 0.5 | platform |
| B-007 | `handel check-config` CLI command; api and worker print the missing settings and exit non-zero | NF-15, BIZ-13 | — | `tests/unit/test_cli.py::test_check_config_lists_missing_settings`, `::test_check_config_ok_offline` | 0.5 | platform |
| B-008 | Evaluate a dedicated secret scanner run unmodified as a separate tool in CI, next to `tools/scan_secrets.py` | RO-18 | — | CI job runs it on every push; a planted key in a test branch fails CI | 0.5 | platform |
| B-009 | Q-03: a second person re-derives all 20 landed-cost cases and fills `verified_by` | RO-20, Q-03, H1 | — | `tests/unit/domain/test_landed_cost.py::test_q03_cases_are_verified` (asserts `verified_by` is set and differs from the implementer) | 1 | AI |
| B-010 | Docs cross-reference check in CI (IDs, links, counts) | v1.1 | — | **Done in v1.1**: `tools/check_docs.py`, `tests/unit/test_tools.py::test_docs_checker_*` | — | platform |

### E-FIX — Review fixes in existing code (W0.2)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-011 | Indian number normaliser: digit grouping (`1,20,000`), `₹`/`Rs`/`/-`, lakh and crore, English number words | RULE-V1, V-04 | — | `tests/unit/domain/test_numbers.py::test_indian_grouping`, `::test_lakh_crore`, `::test_words`; Hypothesis round trip format → parse | 1.5 | core |
| B-012 | Extraction checks RULE-V1 (value in source span) and RULE-V5 (fail → `unverified`, one question, never corrected) | RULE-V1, RULE-V5, SEC-01, V-04 | B-011 | `tests/unit/domain/test_extraction_checks.py::test_value_must_appear_in_span`, `::test_failed_check_marks_unverified` | 1.5 | core |
| B-013 | RULE-V2 unit sanity with category plausible bands; RULE-V3 ranges (GST slabs, credit 0–180, ±X% of history) | RULE-V2, RULE-V3, V-05, V-06, AT-20 | B-012 | `test_extraction_checks.py::test_per_ton_read_as_per_kg_is_unit_suspect` (AT-20), `::test_gst_must_be_a_slab`, `::test_credit_days_range` | 2 | AI |
| B-014 | Scheduled anchoring: a worker timer writes the audit chain head through the `anchor` port every N minutes | SEC-09, V-15, ADR-010 | — | `tests/integration/test_anchoring.py::test_anchor_job_writes_each_head_once` | 1 | platform |
| B-015 | `audit-verify` also checks anchors; tamper-and-rehash fails | SEC-09, V-15, AT-33 | B-014 | `tests/integration/test_anchoring.py::test_rehashed_chain_fails_against_anchor` (AT-33) | 1 | platform |
| B-016 | Adversarial set T-7 v1 (≥ 30 seeded wrong values: unit, digit, injection) and catch-rate test | Q-10, V-04 to V-06 | B-012, B-013, B-004 | `tests/evals/test_t7_catch_rate.py::test_catch_rate_at_least_95_percent` on fixtures | 1.5 | AI |
| B-017 | Perception boundary: planner and intent classifier accept only structured fields and a fixed-vocabulary summary | RULE-V6, SEC-12, V-07, AT-21 | — | `tests/unit/application/test_perception_boundary.py::test_raw_third_party_text_is_rejected`, `::test_injection_fixture_changes_nothing` (AT-21) | 1.5 | AI |
| B-018 | Extend `award_terms_digest` to the RULE-A2 field set; approvals expire (24 h) and are single-use | RULE-A2, RULE-A3, SEC-02, V-08, AT-22 | — | `tests/unit/domain/test_policy_gate.py::test_digest_covers_rule_a2_fields`, `::test_approval_single_use`, `::test_approval_expires`, `::test_price_change_rejects_terms_changed` (AT-22) | 1.5 | core |
| B-019 | Authenticated intents: limit, supplier, mode, margin, cancel and pause need verified confirmation; raising a limit needs `EXCEED_LIMIT` approval | SEC-04, V-10 | — | `test_policy_gate.py::test_raise_limit_needs_approval`, `::test_state_change_needs_verified_identity` | 1.5 | core |
| B-020 | Signed relay tags (HMAC short code bound to case and supplier); `sender_unverified` on relay quotes | SEC-06, V-12, AT-02 | — | `tests/unit/test_relay_tags.py::test_tag_bound_to_case_and_supplier`, `::test_tag_for_other_supplier_is_flagged` | 1.5 | channels |
| B-021 | Migration 0004: `FORCE ROW LEVEL SECURITY` on every unit table; app connects as a non-owner role; `network_reader` role scaffold | SEC-08, V-14 | — | `tests/integration/test_isolation.py::test_every_unit_table_is_isolated` (iterates the catalog), `::test_owner_role_cannot_bypass` | 2 | platform |
| B-022 | PII vault: one data key per person, wrapped by a master key; audit payloads reference the vault | DT-07, V-16, ADR-018 | — | `tests/integration/test_pii_vault.py::test_vault_roundtrip`, `::test_destroyed_key_makes_payload_unreadable` | 2 | platform |
| B-023 | Erasure job: rows deleted or nulled, price points anonymised, vault key destroyed, chain verified afterwards | DT-05, DT-07, AT-12 | B-022 | `tests/integration/test_pii_vault.py::test_erasure_keeps_chain_valid` (AT-12) | 1.5 | platform |
| B-024 | Award IDs and idempotent supplier confirmations; crash test replayed against awards | SEC-10, RULE-A4, V-20, AT-06 | B-018 | `tests/integration/test_crash.py::test_award_confirmations_exactly_once`; `tests/unit/domain/test_policy_gate.py::test_duplicate_confirmation_has_no_effect` | 1.5 | platform |
| B-025 | `LISTEN/NOTIFY` wake-ups with backoff polling (1 s busy → 30 s idle) | V-21, arch §4.1 | — | `tests/integration/test_runtime.py::test_notify_wakes_worker`, `::test_idle_poll_backs_off_to_30s` | 1 | platform |

### E-LEDGER — Own ledger

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-031 | Ledger rules, own payments (direct, simulator) and Postgres store | RULE-LG1 to RULE-LG6, REL-01, ADR-022 | — | **Done in v1.1**: `tests/unit/domain/test_ledger.py`, `tests/unit/test_build_own_ports.py`, `tests/integration/test_ledger_store.py` | — | core |
| B-032 | Build the `payments` adapter from settings (direct, simulator; partner refused until an adapter exists) | REL-01 | — | `tests/unit/test_wiring.py::test_payments_adapter_by_mode`, `::test_partner_mode_without_adapter_fails_fast` | 0.5 | platform |
| B-033 | Reconciliation: compare each book with the simulator/partner statement and with direct-payment proofs; mismatch blocks further instructions | RULE-LG6, FR-PAY-07 | B-032 | `tests/unit/domain/test_reconciliation.py::test_match`, `::test_mismatch_blocks_order`; Hypothesis: any posted sequence reconciles with its own statement | 1.5 | core |
| B-034 | Payment proofs stored through the `storage` port with retention set (DT-10) | FR-PAY-10, DT-10, RO-19 | B-046 | `tests/unit/test_payment_proofs.py::test_proof_evidence_is_stored_with_retention` | 1 | platform |
| B-035 | Every ledger journal appended to the audit chain in the same transaction | DT-04, RULE-E6 | — | `tests/integration/test_ledger_store.py::test_each_journal_is_audited` | 1 | platform |
| B-036 | Ledger statement view for both parties on the case page (read-only) | FR-PAY-02, NF-09 | B-053 | `tests/unit/interfaces/test_case_page.py::test_ledger_statement_rendered_with_unprotected_label` | 1 | channels |

### E-BUY — Buy loop over Telegram, text first (W0.3)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-041 | Telegram adapter in `adapters/telegram/` (optional extra): text, buttons ≤ 4, callbacks, long polling; rate limits | REL-04, M-16 | — | `tests/unit/adapters/test_telegram.py::test_send_text_with_buttons`, `::test_callback_parsed` (recorded Bot API fixtures); vendor-SDK contract passes | 2 | channels |
| B-042 | Telegram webhook endpoint with `secret_token` check and `inbound_event` de-duplication | M-16, arch §4.1 | B-041 | `tests/integration/test_telegram_webhook.py::test_bad_secret_rejected`, `::test_duplicate_update_one_event` | 1 | channels |
| B-043 | Deep-link invites with signed short codes (payload ≤ 64 bytes), MSG-00 | §5.3, MSG-00 | B-041 | `tests/unit/test_invites.py::test_short_code_signed_and_under_64_bytes`, `::test_tampered_code_rejected` | 1 | channels |
| B-044 | Relay adapter: MSG-02R drafts; forwarded-reply matching by tag, then name and number, then asking the owner | M-16, SEC-06, AT-02 | B-020 | `tests/unit/test_relay.py::test_reply_matched_by_tag` (AT-02), `::test_unknown_reply_asks_owner` | 2 | channels |
| B-045 | Templates MSG-00 to MSG-09 as files; MSG-01 lists processors from configuration | §10, DT-06, V-19 | — | `tests/unit/test_templates.py::test_msg01_lists_configured_relaxations`, `::test_every_template_renders` | 1.5 | channels |
| B-046 | Storage wired from settings (filesystem default); S3-compatible adapter as an optional extra | REL-06, RO-16 | B-006 | `tests/unit/test_wiring.py::test_storage_backend_selection`; `tests/integration/test_s3_storage.py` (runs with the `s3` profile) | 1.5 | platform |
| B-047 | Use case: onboarding (unit, owner, PIN hash, suppliers, consent), text only | M-01, DT-01, AT-01 | — | `tests/unit/application/test_onboarding.py::test_owner_and_suppliers_created_with_consent` | 2 | core |
| B-048 | Use case: intake, text need → structured need via the `llm` port (fixtures) → MSG-08 read-back | M-02, FR-BUY-01, AT-01 | B-047 | `tests/unit/application/test_intake.py::test_need_read_back_before_sourcing` | 2 | core |
| B-049 | Use case: sourcing; 3–8 suppliers, MSG-02 or relay, timers T1/T2/deadline | M-03, FR-BUY-02, AT-07 | B-048, B-041 | `tests/unit/application/test_sourcing.py::test_rfqs_sent_and_timers_set`, `::test_silent_supplier_switched_to_relay` (AT-07) | 2 | channels |
| B-050 | Use case: quote ingest (text) → structured quote → extraction checks → landed cost | M-04, M-05, AT-03, AT-04 | B-012, B-013, B-049 | `tests/unit/application/test_quote_ingest.py::test_failed_check_asks_msg04`, `::test_landed_cost_components_labelled` (AT-04) | 2 | core |
| B-051 | Use case: shortlist MSG-09, approval with terms hash, award MSG-06, supplier confirmation | M-07, RULE-A1 to RULE-A4, AT-06, AT-22 | B-018, B-024, B-050 | `tests/unit/application/test_award.py::test_terms_differ_returns_to_owner`, `::test_double_confirm_one_award` (AT-06) | 2 | core |
| B-052 | Planner v0: rules-only next action from the state machine's allowed list; policy gate on every action | M-12, ADR-004, AG-01, AG-02 | B-017 | `tests/unit/application/test_planner.py::test_only_allowed_actions`, `::test_every_action_passes_gate` | 2 | AI |
| B-053 | Case plan and timeline; read-only case page (Jinja2), the seed of the own web app / PWA | M-12, NF-09, REL-04 | B-052 | `tests/unit/interfaces/test_case_page.py::test_plan_and_timeline_rendered`, `::test_page_under_200kb` | 2 | channels |
| B-054 | End-to-end text buy loop on fakes | AT-01 (text), AT-02, AT-04, AT-06, AT-07, AT-08 | B-044, B-051, B-052 | `tests/scenarios/test_buy_loop_text.py::test_need_to_award`, `::test_network_drop_loses_nothing` (AT-08) | 1.5 | channels |

### E-PERC — Perception (W0.4)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-061 | Model gateway: provider per task family from settings, `FixtureLLM` wrapping, retry-with-error once, `model_call` rows with case and order type | arch §7.1, V-25, NF-13 | — | `tests/unit/test_gateway.py::test_family_routes_to_configured_provider`, `::test_retry_once_then_ask_person`, `::test_model_call_recorded` | 2 | AI |
| B-062 | Claude adapter in `adapters/llm_claude/` (optional extra): structured outputs, prompt caching, refusal handling | REL-02, ADR-005 | B-061 | `tests/unit/adapters/test_llm_claude.py` on recorded fixtures: `::test_structured_output_parsed`, `::test_refusal_escalates` | 2 | AI |
| B-063 | Prompts as files (`prompts/<task>/vN.md`) with a loader; version recorded on every call | arch §7.6 | — | `tests/unit/test_prompts.py::test_prompt_version_in_fixture_key` | 1 | AI |
| B-064 | Sarvam adapter in `adapters/sarvam/` (optional extra): STT for voice notes, TTS for decision prompts; caches | REL-03, ADR-006 | B-061 | `tests/unit/adapters/test_sarvam.py` on recorded fixtures | 2 | AI |
| B-065 | Vision quote extraction with per-field confidence and source spans; images need sender confirmation | AI-04, RULE-V4, AT-03 | B-062, B-012 | `tests/unit/application/test_quote_ingest.py::test_photo_quote_needs_confirmation` | 2 | AI |
| B-066 | Intent classification for owner speech, including authenticated intents | AI-03, §5.2, SEC-04 | B-019, B-061 | `tests/unit/application/test_intents.py::test_raise_limit_needs_confirmation` (AT-23 chat variant per B-001) | 1.5 | AI |
| B-067 | Eval harness: runs tasks over T-1, T-2, T-7 and pilot data; writes `evals/results/<date>-<task>-<provider>-<model>.json` | EVD-04, arch §7.6 | B-004, B-061 | `tests/evals/test_harness.py::test_results_file_written_with_metrics` | 2 | AI |
| B-068 | Spend meters and daily caps per relaxation provider; alert at 80% | arch §7.5, NFS-16 | B-061 | `tests/unit/test_spend.py::test_low_priority_waits_near_cap` | 1.5 | platform |

### E-QUOTE — Quoting side (W0.5)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-076 | Rate builder RULE-R1 to RULE-R5 with energy vs fixed power charges | FR-QUO-08, FR-QUO-10, V-24, AT-09 | — | `tests/unit/domain/test_rate_builder.py::test_fixed_charges_go_to_overhead` (AT-09); Hypothesis: rates never negative | 2 | core |
| B-077 | RULE-R6 calibration from reconciled jobs | RULE-R6 | B-076 | `test_rate_builder.py::test_calibration_proposes_adjusted_rates` | 1.5 | core |
| B-078 | Process-time model RULE-T1 to RULE-T5 with versioned tables | FR-QUO-09, V-24 | — | `tests/unit/domain/test_process_time.py::test_laser_cut_time`, `::test_bending_time`, `::test_table_version_in_trace` | 2 | core |
| B-079 | Costing RULE-C1 to RULE-C7; MSG-10 loss warning; floor and target | M-11, FR-QUO-03, FR-QUO-04, AT-10 | B-076, B-078 | `tests/unit/domain/test_costing.py::test_below_cost_warns` (AT-10), `::test_floor_and_target` | 2 | core |
| B-080 | Bill reader AI-09 (fixture-tested) | AI-09 | B-062 | `tests/unit/application/test_bill_reader.py::test_line_items_extracted` | 1.5 | AI |
| B-081 | Drawing reader AI-05 producing process-time inputs for owner confirmation | AI-05, RULE-T4 | B-062, B-078 | `tests/unit/application/test_drawing_reader.py::test_inputs_need_owner_confirmation` | 2 | AI |
| B-082 | Quote export as PDF and editable spreadsheet with open libraries (licence-checked) | FR-QUO-11 | B-079 | `tests/unit/test_quote_export.py::test_pdf_and_xlsx_from_same_sheet` | 2 | channels |
| B-083 | Datasets T-3 (enquiries) and T-4 (hand-worked cost sheets) | Q-05, B-004 | B-004 | Files under `tests/data/` with a README; `tests/evals/test_datasets.py::test_t3_t4_schema` | 2 | AI |

### E-PRIV — Privacy and operations basics (W0.6)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-091 | STOP, DELETE, "what do you have about me"; correction; grievance contact | DT-05, M-13, AT-12 | B-023 | `tests/unit/application/test_rights.py::test_stop_withdraws_consent`, `::test_access_request_lists_data` | 2 | platform |
| B-092 | Retention jobs per data type (raw media 90 days; proofs and payment proofs per the policy) | DT-10, RO-19 | B-046 | `tests/integration/test_retention.py::test_expired_media_deleted_and_logged` | 1.5 | platform |
| B-093 | Observability scrubber with a sink test | DT-06, V-19 | — | `tests/unit/test_scrubber.py::test_no_phone_name_gstin_pin_reaches_any_sink` | 1.5 | platform |
| B-094 | M-14 owner metrics and KPI-01 to KPI-03, KPI-08 | M-14, NF-13 | B-054, B-061 | `tests/unit/application/test_reports.py::test_savings_against_first_quote` | 2 | core |
| B-095 | Ph0 hosting: one VM in an Indian region, compose, Caddy, nightly backups to a second location; staging environment | REL-06, arch §11.1 | B-005 | Staging reachable over HTTPS; restore drill from backup documented with the date | 2 | platform |
| B-096 | Anchor storage on a separate disk plus a replica host in Ph0 hosting | SEC-09 | B-014, B-095 | `audit-verify` passes against both locations on staging | 1 | platform |
| B-097 | Feature flags file per environment for staging and production | arch §12.4 | — | `tests/unit/test_flags.py` (exists) plus a staging flags file reviewed | 0.5 | platform |
| B-098 | Kill switches: pause payments instructions, outbound calls, automatic bids | arch §12.4 | B-097 | `tests/unit/test_kill_switches.py::test_paused_instructions_queue` | 1 | platform |
| B-099 | Ph0 alert rules (outbox stuck, unreconciled ledger, spend cap) in the self-hosted stack | arch §12.3 | B-116 | Prometheus rule tests (`promtool test rules`) in CI | 1 | platform |

### E-PILOT — Pilot and evidence (W0.7)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-101 | Evidence register filled: desk research and online cases, graded and anonymised | EVD-01, EVD-02, V-02 | — | `00-evidence.md` §2 and §3 have graded rows; §7 summary filled | 2 | AI |
| B-102 | Pilot consent signed; relationship disclosed | EVD-03, V-03 | — | Signed consent filed; `00-evidence.md` §4 ticked | 0.5 | core |
| B-103 | Pilot unit onboarded with its real suppliers; rate builder from real bills | EVD-03, M-01 | B-054, B-076, B-095 | Pilot unit live on staging → production | 2 | core |
| B-104 | Four weeks of real purchases and enquiries; ground truth labelled for Q-01, Q-02, Q-05, Q-06 | EVD-03, EVD-04 | B-103 | Labelled files committed; eval results committed | 2 | AI |
| B-105 | Ph0 KPI report: KPI-01, KPI-02, KPI-08 from real cases | KPI-01, KPI-02, KPI-08 | B-104, B-094 | Report committed under `evals/results/` | 1 | core |

### E-CO — Company and IP (W0.1)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-106 | Read the hackathon organisers' published IP terms; record the position of event-period work | LEG-01, OQ-09 | — | Written position filed | 0.5 | core |
| B-107 | Founders' agreement: equity, roles, vesting, IP assignment of existing code | LEG-01 | B-106 | Signed | 1 | core |
| B-108 | Incorporate a private limited company; DPIIT recognition | LEG-01 | B-107 | Certificate of incorporation | 1 | core |
| B-109 | Repository, CI and every relaxation account moved to the company | LEG-01, `external-dependencies.md` | B-108 | `external-dependencies.md` §2 holder column says the company for every row | 0.5 | platform |

### E-OTP — OTP and login (REL-05)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-111 | OTP challenge store (hashed codes, tries, expiry) and use case over `domain/policy/otp.py` | FR-ACC-03, REL-05 | — | `tests/integration/test_otp_store.py::test_code_works_once`, `::test_lockout_after_five_tries` | 1.5 | platform |
| B-112 | Login confirmed through the user's verified Telegram identity (deliver code to the chat) | REL-05, REL-04 | B-041, B-111 | `tests/unit/application/test_login.py::test_code_delivered_to_verified_chat` | 1 | channels |
| B-113 | Email magic link through the `notify` port | REL-05 | B-111 | `tests/unit/application/test_login.py::test_magic_link_single_use` | 1 | channels |
| B-114 | SMS gateway adapter (optional extra) after RO-12 | REL-05, RO-12 | B-111 | Adapter contract test on recorded responses | 1 | platform |
| B-115 | Step-up PIN prompt in web sessions for sensitive actions | SEC-03, SEC-14 | B-113 | `tests/unit/interfaces/test_step_up.py::test_payout_change_needs_pin` | 1 | channels |

### E-OBS — Self-hosted observability

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-116 | OpenTelemetry instrumentation of api and worker (traces with `case_id`, `order_id`; logs) to the self-hosted collector | arch §12.3 | B-093 | `tests/unit/test_tracing.py::test_span_per_inbound_event_has_case_id` (in-memory exporter) | 1.5 | platform |
| B-117 | Grafana dashboards as code (cases and orders by state, outbox lag, ledger reconciliation, spend by provider) | arch §12.3 | B-116 | Dashboards JSON under `deploy/observability/`; load test in the `observability` profile | 1.5 | platform |
| B-118 | Eval dashboards from `model_call` and `evals/results` (replaces a hosted LLM-tracing service) | arch §7.6 | B-067 | Dashboard shows accuracy and cost per task family | 1 | AI |
| B-119 | SLO burn alerts for Ph1 | NFS-13 | B-099 | `promtool test rules` covers burn-rate rules | 1 | platform |

### E-CAT — Catalogue, first slice (W1.1)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-130 | PostGIS-backed `geo` adapter and radius queries (enable the extension in a migration; GiST index on listing points) | RULE-G1, RULE-G2, ADR-016, RO-14 | B-005 | `tests/integration/test_geo_postgis.py::test_radius_query`, `::test_matches_straight_line_within_1_percent` | 2 | platform |
| B-131 | Categories as configuration (spec schema, units, conversions, bands, inspection windows) | FR-CAT-02, ADR-019 | — | `tests/unit/domain/test_categories.py::test_new_category_without_code_change` | 2 | core |
| B-132 | Listings with price slabs; fulfilment totals per mode | FR-CAT-01, FR-CAT-05, RULE-G3 | B-131 | `tests/unit/domain/test_fulfilment.py::test_total_per_mode` (AT-24 part) | 2 | core |
| B-133 | Search: full-text on spec fields + distance | FR-CAT-03, FR-CAT-04 | B-130, B-132 | `tests/integration/test_search.py::test_nearby_listings_with_distance` (AT-24 part) | 2 | platform |

### E-VER — Own verification (W1.7)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-140 | GSTIN structure and check character; PAN structure; PAN inside GSTIN must match | FR-TRUST-01, AT-36 | — | `tests/unit/domain/test_business_ids.py::test_gstin_checksum`, `::test_pan_matches_gstin` (AT-36 part); Hypothesis: a valid GSTIN with any one character changed fails | 1.5 | core |
| B-141 | Self-hosted OCR service behind the `ocr` port (open engine, run unmodified) | FR-TRUST-01, `ocr` port | B-006 | `tests/unit/adapters/test_ocr_http.py` on recorded responses; licence row in `licenses.md` | 2 | AI |
| B-142 | Document upload, OCR, extraction of registration fields; RULE-V checks | FR-TRUST-01, M-22 | B-141, B-012 | `tests/unit/application/test_verification.py::test_document_fields_extracted_and_checked` | 2 | AI |
| B-143 | Name and address cross-matching across documents and profile | M-22 | B-142 | `test_verification.py::test_mismatch_goes_to_review` | 1.5 | core |
| B-144 | Operator review queue in the console; outcome, checker and date recorded | M-22, NF-07, AT-36 | B-143, B-053 | `tests/unit/interfaces/test_operator_console.py::test_review_raises_level` (AT-36 part) | 2 | channels |
| B-145 | Manual official-portal check record (portal, result, date, operator), within terms | M-22, RO-11, OQ-13 | B-144 | `test_verification.py::test_portal_check_recorded_with_source` | 1 | channels |
| B-146 | Verification levels shown everywhere; fraud holds block list, bid and payout | FR-TRUST-02, FR-TRUST-09 | B-144 | `tests/unit/domain/test_trust.py::test_held_unit_cannot_bid_or_list` | 1.5 | core |

### E-TRN — Own transporter network (W1.9)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-150 | Transporters onboard as units (routes, vehicle types, capacity) | M-24, FR-LOG-01 | B-047 | `tests/unit/application/test_transporters.py::test_transporter_onboarded_as_unit` | 1.5 | core |
| B-151 | Freight request through the M-18 request-and-bid flow | M-24, M-18, AT-37 | B-150, W1.2 | `tests/unit/application/test_freight.py::test_freight_request_reaches_route_transporters` | 2 | core |
| B-152 | Best freight bid in the door-delivery total | FR-LOG-01, RULE-G3, AT-37 | B-151, B-132 | `test_freight.py::test_best_bid_in_total` (AT-37) | 1 | core |
| B-153 | Loading slots for own-vehicle collection | FR-LOG-03 | B-132 | `tests/unit/application/test_slots.py::test_slot_shared_with_consent` | 1.5 | channels |

### E-LEDGER (Ph1) — Direct payments and the simulator in staging (W1.6)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-160 | Direct-payment use case: MSG-30 to the buyer, proof upload, MSG-31 to the seller, confirmation → ledger | FR-PAY-06, FR-PAY-10, AT-35 | B-032, B-034 | `tests/scenarios/test_direct_payment.py::test_recorded_only_after_seller_confirms` (AT-35) | 2 | core |
| B-161 | Release-decision function RULE-E1 to RULE-E6 over order state, proof, window and disputes → ledger instruction or none | FR-PAY-03, RULE-E1 to RULE-E6 | B-033 | `tests/unit/domain/test_release.py::test_no_release_without_proof_and_window`; Hypothesis: never releases twice | 2 | core |
| B-162 | Fee rules RULE-FEE1 to RULE-FEE4, including invoiced fees on direct orders (per B-003) | BIZ-01, RULE-FEE1 to RULE-FEE4, AT-29 | B-003 | `tests/unit/domain/test_fees.py::test_same_fee_for_competing_offers` (AT-29), `::test_direct_order_fee_invoiced` | 1.5 | core |
| B-163 | Escrow flow end to end against the own simulator on staging | AT-27, M-23 | B-161, B-162 | `tests/scenarios/test_escrow_simulator.py::test_release_once_minus_fee` (AT-27) | 1.5 | platform |
| B-164 | Payout details with step-up and cooling-off | SEC-14, AT-32 | B-115 | `tests/unit/application/test_payouts.py::test_change_needs_pin_and_waits` (AT-32) | 1.5 | platform |

### E-MODEL — Self-hosted model evaluation (W1.16)

| ID | Task | Refs | Depends on | Acceptance | Est | Role |
|---|---|---|---|---|---|---|
| B-170 | Shortlist open-weight LLM candidates (2–3 families, 2 sizes each) and record licences and usage limits | REL-02, RO-09, OQ-10 | — | `licenses.md` §3 rows filled with model-card links; only commercially usable weights remain | 1 | AI |
| B-171 | Shortlist Indic ASR/TTS candidates for the pilot language; record licences | REL-03, RO-09 | — | `licenses.md` §3 rows filled | 1 | AI |
| B-172 | Hardware sizing: GPU memory and throughput needed per candidate at pilot load; hosting options in an Indian region | OQ-11, RO-13 | B-170 | Sizing note in this file §7 with numbers and sources | 1.5 | platform |
| B-173 | Run the `models` profile locally; record T-1/T-2 fixtures from candidates through `SelfHostedLLM` | REL-02 | B-067, B-170 | Fixtures committed; `tests/evals/test_selfhosted_fixtures.py` replays them | 2 | AI |
| B-174 | Eval: `understanding` family (classify_intent, extract_need) hosted vs self-hosted | §7.2 eval gate | B-173 | `evals/results/*-understanding-*.json` for each candidate | 1.5 | AI |
| B-175 | Eval: `extraction` family (text quotes) hosted vs self-hosted; Q-01, Q-10 | §7.2 eval gate | B-173, B-016 | Results committed | 2 | AI |
| B-176 | Eval: STT on T-2 for Indic ASR candidates; Q-02 | §7.3 | B-171 | Results committed | 2 | AI |
| B-177 | Go/no-go per task family with the cost comparison; switch passing families in staging settings | REL-02, REL-03, §7 | B-174, B-175, B-176, B-172 | Decision table in §7 filled; staging settings changed only for passing families | 1 | AI |

## 5. Sprints 1 and 2

Ph0 critical path first: cleanup leftovers, the review fixes in existing code, ledger wiring and the text buy loop with extraction checks. Each sprint ends with a review of its acceptance tests running and `make check` green on `main`.

### Sprint 1 (2 weeks) — clean base and the first review fixes

| Role | Tasks | Ideal days |
|---|---|---|
| core | B-001 (0.5), B-003 (1), B-011 (1.5), B-012 (1.5), B-018 (1.5), B-019 (1.5) | 7.5 |
| platform | B-005 (1), B-006 (0.5), B-007 (0.5), B-008 (0.5), B-021 (2), B-025 (1), B-014 (1), B-032 (0.5) | 7 |
| channels/UX | B-041 (2), B-042 (1), B-043 (1), B-020 (1.5), B-045 (1.5) | 7 |
| AI | B-002 (0.5), B-004 (1), B-009 (1), B-013 (2), B-061 (2), B-063 (1) | 7.5 |

**Sprint 1 exit:** MS-0; V-04, V-05, V-06, V-08, V-10, V-14, V-21 merged; Telegram adapter sends and receives text on fixtures.

### Sprint 2 (2 weeks) — hardened core and the text buy loop

| Role | Tasks | Ideal days |
|---|---|---|
| core | B-047 (2), B-048 (2), B-050 (2), B-051 (2) | 8 |
| platform | B-015 (1), B-022 (2), B-024 (1.5), B-035 (1), B-046 (1.5) | 7 |
| channels/UX | B-044 (2), B-049 (2), B-053 (2), B-054 (1.5) | 7.5 |
| AI | B-016 (1.5), B-017 (1.5), B-052 (2), B-066 (1.5) | 6.5 |

**Sprint 2 exit:** MS-1; V-07, V-12, V-15, V-16 (vault; erasure job in Sprint 3), V-20 merged; the text buy loop passes `tests/scenarios/test_buy_loop_text.py` on fakes.

### Later sprints (epic level)

| Sprint | Focus | Epics and main tasks |
|---|---|---|
| 3 | Perception and privacy | E-PERC (B-062, B-064, B-065, B-067, B-068); E-PRIV (B-023 erasure, B-091, B-093); E-LEDGER (B-033, B-034); E-QUOTE start (B-076, B-078) |
| 4 | Quoting and Ph0 hosting | E-QUOTE (B-077, B-079 to B-083); E-PRIV (B-092, B-094 to B-099); E-OBS (B-116, B-117); E-MODEL spike start (B-170 to B-172) |
| 5–6 | Pilot | E-PILOT (B-101 to B-105) for four weeks; E-CO (B-106 to B-109) in parallel; E-MODEL (B-173 to B-177); fixes from pilot use |
| 7–14 (Ph1) | Cluster MVP | E-CAT, W1.2 requests and bids, W1.3 optimality and bidding, W1.4 seller agent, W1.5 orders, E-LEDGER Ph1 (B-160 to B-164), E-VER, W1.8 disputes, E-TRN, W1.10 referral, W1.11 web app and accounts with E-OTP, W1.12 hosting with E-OBS, W1.13 legal and pricing, W1.14 cluster launch, W1.15 model routing |

## 6. Critical path and parallel work

```mermaid
flowchart LR
    B011[B-011 numbers] --> B012[B-012 RULE-V1/V5] --> B013[B-013 RULE-V2/V3]
    B047[B-047 onboarding] --> B048[B-048 intake] --> B049[B-049 sourcing]
    B041[B-041 Telegram] --> B049
    B012 --> B050[B-050 quote ingest]
    B013 --> B050
    B049 --> B050
    B018[B-018 terms digest] --> B024[B-024 award IDs] --> B051[B-051 award]
    B050 --> B051
    B020[B-020 relay tags] --> B044[B-044 relay] --> B054[B-054 buy loop e2e]
    B017[B-017 boundary] --> B052[B-052 planner v0] --> B054
    B051 --> B054
    B054 --> B103[B-103 pilot onboarding]
    B076[B-076 rate builder] --> B079[B-079 costing] --> B103
    B078[B-078 process time] --> B079
    B005[B-005 compose verified] --> B095[B-095 Ph0 hosting] --> B103
    B103 --> B104[B-104 four weeks of pilot] --> B105[B-105 KPI report] --> G0{{Ph0 gate}}
    B106[B-106 IP terms] --> B107[B-107 agreement] --> B108[B-108 incorporation] --> G0
```

**On the critical path:** B-011 → B-012 → B-013 → B-050 → B-051 → B-054 → B-103 → B-104 → B-105 → Ph0 gate, together with B-047 → B-048 → B-049 and the company track (B-106 → B-108).

**Can run in parallel** with the critical path: the platform review fixes (B-021, B-022, B-023, B-025, B-014, B-015); E-PERC once B-061 lands; E-QUOTE (needs only the rules); E-PRIV and E-OBS; the self-hosted model spike (E-MODEL) on the AI track; E-CO entirely outside engineering.

## 7. Self-hosted model track (REL-02, REL-03)

**Goal:** replace hosted model and speech APIs with open models on Handel's own infrastructure, one task family at a time, only where the evals say it's as good and no more expensive.

**What to compare**

| Track | Candidates (to shortlist in B-170/B-171) | Licence checks before any run |
|---|---|---|
| LLM: understanding (`classify_intent`, `extract_need`, `classify_category`) | 2–3 open-weight instruction-tuned families, a small and a medium size each, served through an OpenAI-compatible server | Commercial use allowed; usage limits (user counts, acceptable-use terms); attribution; whether outputs may train other models |
| LLM: extraction (text quotes; vision later) | Same families; vision-capable variants for photo quotes in a later round | Same |
| ASR (voice notes) | Open Indic ASR models covering the pilot cluster's language, starting with AI4Bharat IndicConformer | Model and training-data licence; commercial use |
| TTS (decision prompts) | Open Indic TTS models for the pilot language | Same, plus voice-cloning restrictions |

**Hardware.** Size in B-172: GPU memory to hold each candidate at the chosen precision; throughput at pilot load (a few hundred model calls a day per unit, arch §11.3); one GPU host in an Indian region versus CPU-only for the small understanding models. Record numbers and sources here before buying anything (OQ-11, RO-13).

**Datasets and pass thresholds** (spec §14; datasets defined by B-004):

| Task family | Metric | Dataset | Pass threshold |
|---|---|---|---|
| understanding | Q-02 need understanding | T-2 + pilot | ≥ 85% structured correctly without correction; and not more than 2 points below the hosted adapter |
| extraction (typed/printed) | Q-01 field accuracy | T-1 + pilot quotes | ≥ 90%; and not more than 2 points below the hosted adapter |
| extraction checks | Q-10 catch rate | T-7 | ≥ 95% (the checks are rules, so this guards against models that make unit or digit errors the checks can't see) |
| listings (Ph1) | Q-11 | T-8 | ≥ 90% typed |
| ASR | Q-02 on voice; word error rate on T-2 | T-2 recordings | Q-02 ≥ 85% on voice input; WER reported per noise level |
| TTS | Listening test with pilot users | Fixed decision prompts | Understood without repeat in ≥ 90% of prompts |

**Cost comparison.** For each family, cost per completed case = (GPU host cost per month ÷ completed cases per month) + operations time, against hosted tokens per case × price (arch §7.5). Count only the cases the family actually serves.

**Go/no-go** (B-177), one row per family:

| Family | Candidate | Quality vs threshold | Cost per case vs hosted | Decision | Date |
|---|---|---|---|---|---|
| understanding | | | | | |
| extraction | | | | | |
| planning | | | | | |
| writing | | | | | |
| calls (Ph2) | | | | | |
| STT | | | | | |
| TTS | | | | | |

A **go** changes only that family's `HANDEL_LLM_PROVIDER_<FAMILY>` (or `HANDEL_SPEECH_PROVIDER_<DIR>`) in staging, then production after a week of shadow comparison. The hosted adapter stays installed as the fallback until two clean months.

## 8. Risks of building in-house

| Risk | Early warning | Mitigation |
|---|---|---|
| **GPU cost** higher than the hosted APIs it replaces | B-172 sizing above the hosted spend for the same cases | Switch only families that pass the cost comparison; small models on CPU for understanding; share one GPU host across families |
| **Model quality in Indian languages** below targets | B-174 to B-176 results below thresholds | Keep hosted adapters per family; text-only always works; templates first for outbound messages (arch §7.2) |
| **OCR quality on handwritten slips** | Low Q-01 on handwritten quotes; many verification documents sent to review | Images always need sender confirmation (RULE-V4); printed documents first; operator review queue; report accuracy per format |
| **Operator workload for verification** | Review queue older than 48 hours; cost per verified unit rising | Format and checksum checks before review; OCR pre-fill; levels ask only for what they need; operators paid per activated unit [A-19] |
| **Payment disputes without escrow** | Disputes on unprotected orders; units refusing direct payment | Unprotected label and MSG-30 warning; proof and seller confirmation; dispute policy (B-003); dispute and withdrawal history in scores; partner escrow when volume justifies (REL-01) |
| **Self-hosted services to run** (storage, observability, model server) | On-call load; missed backups | Compose profiles first, managed only through REL-06 commodity hosting; restore drills monthly; dashboards and alerts as code |
| **Licence surprises** in models or AGPL services | A licence row can't be filled | Licence check in CI for Python; `licenses.md` rows required before use; AGPL services only unmodified and separate |

## 9. Proprietary-readiness checklist

Status at 28 Nov 2026 (v1.1). Tick in the PR that completes each item.

- [x] Every core capability in the build-own brief §2.2 has an in-house implementation or scaffold: ledger (rules, store, simulator, direct mode), geo (straight line), audit anchors (signed write-once files), object storage (filesystem), fakes for every port.
- [ ] Own verification built (E-VER), own transporter network built (E-TRN), catalogue and search on PostGIS (E-CAT), self-hosted observability wired (E-OBS), own document generation (B-082).
- [x] Every external call goes through a port with a fake: channel, speech, llm, storage, clock, payments, otp, notify, geo, ocr, anchor.
- [x] Vendor SDKs can be imported only inside their own adapter (architecture test); `application/` imports ports only (import-linter).
- [x] Licences recorded (`licenses.md`) and checked in CI for Python dependencies.
- [ ] Licences recorded for every separately run service image and for model weights in use (RO-06, RO-09).
- [x] No business data is held only outside Handel: the ledger, cases and audit chain live in Handel's Postgres; chat apps and model APIs receive copies of the minimum needed.
- [x] The full stack runs offline: verified by running api and worker against a fresh Postgres with no external keys (`/health/ready` = 200).
- [ ] The same verified through `docker compose up` on two machines (B-005).
- [x] Every relaxation in use is listed with its data, port, fake, fallback and exit plan (`external-dependencies.md`).
