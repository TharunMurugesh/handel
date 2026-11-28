# Handel Network — External Accounts and Partners Register

| | |
|---|---|
| **Purpose** | Every external account and partner exists, and its limits, costs and settings are **verified on the provider's own console or contract**. |
| **Rule** | **No secrets in this file.** Keys go in `.env` (local), the cloud secret store (staging, production) or GitHub Actions secrets. |
| **Owner** | The company (LEG-01): accounts are opened in the company's name, not a founder's personal name, wherever the provider allows it. |
| **Re-check** | At the start of every phase and whenever a provider changes its terms. |

"Expected" values come from [`03-architecture.md`](03-architecture.md) v1.0 §7 and §11 and are **unverified for our account**. Replace them with what the console or contract shows, and fill in the date.

## 1. Platform services

| Service | Used for | Phase | Expected limit or cost (unverified) | Verified | Account holder (role) | Verified on |
|---|---|---|---|---|---|---|
| Telegram bot — staging | Staging bot | Ph0 | Bot API ≈ 1 msg/s per chat, ≈ 30/s overall | | | |
| Telegram bot — production | Main bot | Ph0 | Same | | | |
| Claude API (Anthropic) | LLM tasks: extraction, vision, intent, planner, call turns | Ph0 | Per-token pricing; rate limits per the console's tier; **check data retention settings** | | | |
| Sarvam AI | STT, TTS, translate; realtime STT/TTS for calls | Ph0 | PAYG: STT ₹0.49/min, TTS `bulbul:v4-flash` ₹1/1k chars; 20 concurrent STT sockets, 60 TTS. **Set workspace data retention** (default is indefinite) | | | |
| Vobiz | Phone calls | Ph2 | KYC (PAN + GST for the company); a **regular** Indian number (not 140-series); trial numbers are outbound only; per-minute rate to confirm. **Get written confirmation of the supplier-quote-call use case (A-18, LEG-07)** | | | |
| Database (Ph0: Postgres on VM or managed free tier; Ph1: managed Postgres + PostGIS, Indian region) | Main store | Ph0 / Ph1 | PITR, backups, PostGIS available | | | |
| Object storage (S3-compatible, with object lock) | Media, drawings, proofs of delivery, audit anchors | Ph0 | Object lock in compliance mode for the anchor bucket | | | |
| Compute (Ph0: one VM in an Indian region; Ph1: managed app hosting) | API, worker, voice | Ph0 / Ph1 | | | | |
| Domain and TLS | Web app, webhooks, partner callbacks | Ph0 | | | | |
| Sentry | Error tracking | Ph0 | PII scrubbing configured (DT-06) | | | |
| Grafana Cloud | Traces, metrics, logs, SLOs | Ph0 | PII scrubbing configured | | | |
| Langfuse | LLM traces, eval scores | Ph0 | PII scrubbing configured | | | |
| GitHub (company organisation) | Repo, Actions CI, container registry | Ph0 | Minutes cap for private repos | | | |

## 2. Partners (evaluate at least two of each before choosing)

| Partner type | Used for | Phase | Must support | Candidates evaluated | Chosen | Contract signed |
|---|---|---|---|---|---|---|
| **Escrow / payment aggregator** (RBI-authorised PA or bank) | Hold, release, refund order funds (FR-PAY) | Ph1 | Marketplace escrow; release and partial refund by API with our instruction ID; signed webhooks; statements for reconciliation; payout-account verification; sandbox (OQ-03) | | | |
| **Business verification** | GST, PAN, Udyam, MCA checks (FR-TRUST-01) | Ph1 | Lookups against official records; registered name and address; per-check pricing; data handling terms (OQ-06) | | | |
| **Logistics** | Delivery quotes, booking, tracking (FR-LOG) | Ph1 / Ph2 | Intra-city and intercity quotes by API; signed status webhooks | | | |
| **Maps and routing** | Geocoding, road distance (RULE-G1) | Ph1 | India coverage; per-request pricing; caching allowed by terms | | | |
| **Cross-border payment aggregator (PA-CB)** | Exports (FR-PAY-08) | Ph4 | RBI PA-CB authorisation for the needed direction | | | |
| **TReDS / lenders** | Invoice discounting, working capital (FR-FIN) | Ph3 | Consent-based data sharing | | | |

## 3. Professional advisers

| Adviser | For | Phase | Engaged | Date |
|---|---|---|---|---|
| Company secretary / lawyer | Incorporation, founders' agreement, IP assignment (LEG-01) | Ph0 | | |
| Chartered accountant | GST and income-tax setup as an e-commerce operator; fee invoicing (LEG-04) | Ph1 (before first paid order) | | |
| Lawyer (commercial / privacy) | Terms, dispute policy, privacy notice review (LEG-06, LEG-08) | Ph1 | | |

## 4. Fallbacks if an account can't be created

| If this fails | Use instead |
|---|---|
| Free VM capacity in an Indian region (Ph0) | A small paid VM in an Indian region |
| Managed Postgres with PostGIS | Postgres + PostGIS on a VM with PITR backups to object storage |
| Langfuse | `model_call` table only |
| Preferred escrow partner | The second evaluated partner (adapter per partner) |
| Logistics partner API | Seller-quoted delivery and pickup only |
