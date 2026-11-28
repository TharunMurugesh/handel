# Handel Network — Open Review Items

| | |
|---|---|
| **Date** | 2026-11-28 |
| **Raised during** | v1.1 build-own cleanup (`cleanup-report.md`) and the v1.0 docs review before it |
| **How to close** | Decide, update the named documents, and move the row to §4 with the date and the commit |

## 1. Decisions needed

| ID | Item | Why it's open | Options | Affects |
|---|---|---|---|---|
| RO-01 | **AT-23 is in the Ph0 gate but is a phone-call scenario** ("a caller using the owner's number says 'raise my limit to 80'"). Calls are Ph2 and off by default (REL-07). | The Ph0 gate can't pass a call scenario with calls off. | (a) Reword AT-23 for chat (a forwarded or unverified chat message asks to raise a limit) and keep it in Ph0; add the call variant to the Ph2 gate. (b) Move AT-23 to the Ph2 gate. | Spec §15, §16; plan §3, §4 gate |
| RO-02 | **PIN lockout arrives a phase after the PIN.** SEC-03 (step-up PIN in chat and web) is Ph1; SEC-05 (lockout) is Ph2. SEC-05 says "per user", arch §6.2/§9 and plan W2.5 say "per owner". | A phase with a PIN but no lockout; delegates make "user" and "owner" differ. | Move SEC-05's chat/web lockout to Ph1 (keep the DTMF parts in Ph2) and settle on "per user". | Req SEC-03, SEC-05; arch §6.2, §9; plan W2.5 |
| RO-03 | **Fees on direct-payment orders.** FR-PAY-05 says the fee is "deducted at release". With direct payments first (REL-01) there is no release; the ledger invoices the fee instead (RULE-LG5, `fee_invoice`). | FR-PAY-05 and RULE-FEE4 describe escrow only. | Reword FR-PAY-05 and RULE-FEE4: deducted at release for escrow orders, invoiced to the payer for direct orders; set payment terms for fee invoices with the CA (LEG-04). | Req FR-PAY-05; spec §8.11 |
| RO-04 | **Disputes on unprotected orders.** FR-PAY-03, FR-DSP-03/04 and AT-28 assume escrow pauses release. A direct-payment order has nothing to pause. | Until a REL-01 partner is live, a dispute outcome can only become a record, a refund request between the parties and score entries. | Publish a dispute policy for unprotected orders (LEG-06): evidence, deadlines, outcome recorded, refund confirmed by the buyer, score entries; AT-28 runs against the simulator for escrow orders and gets a direct-order variant. | Req FR-DSP-03/04; spec M-26, AT-28; legal terms |
| RO-05 | **Test datasets T-1 to T-9 are cited but never defined**, and T-5 isn't mentioned anywhere. | Eval targets in spec §14 point at datasets nobody has specified. | Add a dataset table to spec §14: ID, contents, size, who makes it, labelling rules, where it lives. | Spec §14; arch §7.6; plan W0.4, W0.5; build plan §7 |

## 2. Checks to make (facts this change couldn't verify)

| ID | Check | Why | Where to record |
|---|---|---|---|
| RO-06 | **Compose image tags** (`postgis/postgis:16-3.4-alpine`, `ollama/ollama:0.3.6`, `otel/opentelemetry-collector-contrib:0.104.0`, `prom/prometheus:v2.53.0`, `grafana/loki:3.1.0`, `grafana/grafana:11.1.0`, the pinned MinIO tag) exist and start | Docker wasn't available on the machine that made this change. The offline boot was verified by running api and worker directly against Postgres 18, not through compose. | `licenses.md` §2; `cleanup-report.md` |
| RO-07 | **`docker compose up` → `/health/ready` = 200** on a fresh clone, on two machines | NF-15 acceptance; also the open H0 gate item | Plan Appendix A H0 gate; AT-34 |
| RO-08 | **MinIO community distribution and licence** for the pinned image, or choose another self-hosted S3-compatible server | Licence policy for separately run services | `licenses.md` §2 |
| RO-09 | **Open-weight LLM and Indic ASR/TTS licences** allow commercial use in Handel's context, with any usage limits | REL-02, REL-03 target; OQ-10 | `licenses.md` §3 |
| RO-10 | **OpenStreetMap ODbL** obligations for self-hosted routing | Own road distance later (RULE-G1) | `licenses.md` §1; OQ-12 |
| RO-11 | **Official public portals' terms** for manual checks by operators (GST, Udyam, MCA) | Own verification must stay within each portal's terms; no scraping | Operator playbook; OQ-13 |
| RO-12 | **SMS rules for OTP in India** (sender ID and template registration with the chosen gateway) | REL-05 SMS fallback | `external-dependencies.md` §2 |
| RO-13 | **GPU sizing and hosting** in an Indian region for self-hosted models | REL-02, REL-03; OQ-11 | Build plan §7; arch §11.1 |

## 3. Known gaps left for the build plan

| ID | Gap | Planned in |
|---|---|---|
| RO-14 | No PostGIS on the development machine, so the PostGIS-backed geo adapter and radius queries were not built; own straight-line distance is in place | Build plan B-130 (W1.1) |
| RO-15 | Hosted adapters (`llm_claude`, `sarvam`, `telegram`) don't exist yet; their SDKs will be optional extras, guarded by the vendor-SDK contract | Build plan B-041, B-062, B-064 |
| RO-16 | `HANDEL_STORAGE_BACKEND=s3` is a valid setting but no S3 adapter exists yet, and storage isn't wired into the app; filesystem storage is the default | Build plan B-046 |
| RO-17 | Anchoring isn't scheduled and `audit-verify` doesn't check anchors yet; the adapter and verify function exist | Build plan B-014, B-015 |
| RO-18 | The secret scan is a small in-house pattern check; a dedicated scanner (run unmodified as a separate tool) could be added | Build plan B-008 |
| RO-19 | Retention period for payment proofs (DT-10) isn't defined | Build plan B-034, B-092 |
| RO-20 | Q-03: the 20 landed-cost cases still need re-deriving by a second person (H1 gate) | Build plan B-009 |

## 4. Resolved

| ID | Item | Resolution | Date |
|---|---|---|---|
| RO-R1 | DT-07 (crypto-shredding) and SEC-09 (anchors) were Ph1 in requirements, while the plan scheduled V-15/V-16 in Ph0 and the Ph0 gate needs AT-12 | The v1.1 build-own brief schedules V-15 and V-16 in Sprint 1–2 (Ph0). DT-07 and SEC-09 moved to Ph0 in requirements v1.1. | 2026-11-28 |
| RO-R2 | Requirements §16 didn't match the requirement rows (Shoulds listed as Musts; FR-ACC-03, FR-MKT-02, FR-QUO-07/11, BD-05, EVD-05/06 missing; FR-SELL-05 in the wrong phase) | §16 regenerated from the rows in v1.1, with Must, Should and Could columns | 2026-11-28 |
| RO-R3 | Requirements §3 pointed EVD to §15 | Corrected to §14 | 2026-11-28 |
| RO-R4 | `docs/README.md` had broken links and duplicated an outdated root README | Moved to the root README; links resolve | 2026-11-28 |
