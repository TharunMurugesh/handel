# Handel Network — External Dependencies Register

| | |
|---|---|
| **Version** | 1.1 |
| **Date** | 2026-11-28 |
| **Replaces** | `accounts.md` (v1.0 accounts and partners register; now a pointer here) |
| **Policy** | Build-own (BIZ-13, ADR-021). An outside service is used only as one of the relaxations below. Anything else needs a new REL entry in [`01-requirements.md`](01-requirements.md) §19 first. |
| **Rule** | **No secrets in this file.** Keys go in `.env` (local), the cloud secret store (staging, production) or GitHub Actions secrets. |
| **Account holder** | **The company** (LEG-01), never a founder personally. Where a provider only allows a person, record the role and move the account when the provider allows it. |
| **Re-check** | At the start of every phase, and whenever a provider changes its terms or prices. |

## 1. Relaxations

Every row has a port, an in-memory fake and (where stated) an in-house fallback. No relaxation holds business logic or the only copy of business data.

| REL | Service | What leaves Handel (minimum) | Port | Fake | In-house fallback | Exit plan | Settings (`HANDEL_…`) | Phase |
|---|---|---|---|---|---|---|---|---|
| **REL-01** | Bank or RBI-authorised payment aggregator: escrow for customer funds | Order ID, amount, buyer and seller payout identifiers, release and refund instructions | `payments` | `InMemoryPayments` (own escrow simulator) | **Direct payments** between the parties, recorded in the own ledger with proof and seller confirmation (labelled unprotected) | The own ledger is the record; a partner is one adapter (`adapters/payments_partner/`). Switching partners means a new adapter and a reconciliation run; switching back to direct means turning `PAYMENTS_MODE=direct` for new orders | `PAYMENTS_MODE`, `PAYMENTS_PARTNER_*` | Not before volume justifies it (OQ-03) |
| **REL-02** | Hosted LLM API (currently Claude, Anthropic) | Per task: the text or image to read and the case facts needed; batch extraction redacts names, phones and GSTINs (arch §10.3) | `llm` | `ScriptedLLM`, fixtures (`FixtureLLM`) | **Self-hosted open-weight model** (`adapters/llm_self_hosted`) once the eval gate passes per task family | Per-family provider setting; prompts are Handel's files; fixtures record both providers on the same requests, so the eval harness compares them directly | `LLM_PROVIDER_<FAMILY>`, `ANTHROPIC_API_KEY`, `LLM_SELF_HOSTED_*` | Ph0 (hosted), self-hosted per family after the spike |
| **REL-03** | Hosted speech API (currently Sarvam) | Voice notes and TTS text; live call audio only from Ph2 | `speech` | `ScriptedSpeech`, fixtures (`FixtureSpeech`) | **Self-hosted Indic ASR/TTS** (`adapters/speech_self_hosted`); text-only always works | Same as REL-02, per direction (STT, TTS) | `SPEECH_PROVIDER_STT`, `SPEECH_PROVIDER_TTS`, `SARVAM_API_KEY`, `SPEECH_SELF_HOSTED_BASE_URL` | Ph0 (hosted), self-hosted after the spike |
| **REL-04** | Telegram Bot API (WhatsApp Business later) | Message text, voice notes, images and buttons for that chat; chat IDs | `channel` | `InMemoryChannel` | **Own web app / PWA** and owner relay | All state is in Handel; a channel is an adapter. Users can move to the web app or another channel without losing cases | `TELEGRAM_*`, `WHATSAPP_*` | Ph0 (Telegram), WhatsApp when users need it |
| **REL-05** | SMS gateway for OTP; email relay for magic links and receipts | Phone number or email address and the code or message | `otp`, `notify` | `InMemoryOtpDelivery`, `InMemoryNotifier` | Codes generated and checked in-house; delivered through the user's verified Telegram chat, or an email magic link, before SMS | Any gateway behind the port; no codes stored at the provider | `OTP_PROVIDER`, `SMS_GATEWAY_API_KEY`, `EMAIL_RELAY_URL` | Ph1 (web login) |
| **REL-06** | Commodity infrastructure: VMs or a container host, managed Postgres, a domain and TLS | Everything Handel stores (encrypted at rest by the host; phone numbers also encrypted per column) | — | Local compose stack | Any other container host and plain Postgres | Containers only; plain Postgres + PostGIS; no vendor-specific queues, functions or databases. Data stays in an Indian region. Backups to a second location Handel controls | `DATABASE_URL`, storage settings | Ph0 (one VM), Ph1 (managed Postgres) |
| **REL-07** | Telephony provider (currently Vobiz) | Phone numbers in the owner's book, call audio, DTMF events (PIN digits scrubbed before storage) | `channel` (calls) | `InMemoryChannel` | Chat | Off by default; calls are a channel like any other | `CALLS_ENABLED`, `VOBIZ_*`, `PUBLIC_BASE_URL` | Ph2 at the earliest, after the go/no-go (V-01) |

## 2. Accounts to open and verify

Fill in each row on the provider's own console or contract. "Expected" values come from [`03-architecture.md`](03-architecture.md) §7 and §11 and are **unverified for our account**.

| REL | Account | Used for | Expected limit or cost (unverified) | Verified | Holder (company role) | Verified on |
|---|---|---|---|---|---|---|
| REL-04 | Telegram bot — staging | Staging bot | Bot API ≈ 1 msg/s per chat, ≈ 30/s overall | | | |
| REL-04 | Telegram bot — production | Main bot | Same | | | |
| REL-02 | Claude API (Anthropic) | Hosted LLM adapter | Per-token pricing; rate limits per the console's tier; **check data retention settings** | | | |
| REL-03 | Sarvam AI | Hosted speech adapter | PAYG: STT ₹0.49/min, TTS `bulbul:v4-flash` ₹1/1k chars; 20 concurrent STT sockets, 60 TTS. **Set workspace data retention** (default is indefinite) | | | |
| REL-05 | SMS gateway (to choose) | OTP fallback | Per-SMS price; DLT template registration for Indian SMS (**check**) | | | |
| REL-05 | Email relay (to choose) | Magic links, receipts | Per-message price; SPF/DKIM on Handel's domain | | | |
| REL-06 | Compute in an Indian region | api, worker, voice; GPU host later (OQ-11) | | | | |
| REL-06 | Managed Postgres + PostGIS (Ph1) | Main store | PITR, backups, PostGIS available | | | |
| REL-06 | Domain and TLS | Web app, webhooks | | | | |
| REL-06 | GitHub (company organisation) | Repo, Actions CI, container registry | Minutes cap for private repos | | | |
| REL-07 | Vobiz | Phone calls (Ph2) | KYC (PAN + GST for the company); a **regular** Indian number; trial numbers are outbound only; per-minute rate to confirm. **Get written confirmation of the supplier-quote-call use case (A-18, LEG-07)** | | | |
| REL-01 | Escrow partner (evaluate at least two) | Escrow when volume justifies it | Marketplace escrow; release and partial refund by API with our instruction ID; signed webhooks; statements; payout-account verification; sandbox | | | |

## 3. No longer external (v1.0 → v1.1)

These were outside services in v1.0 and are now Handel's own (ADR-021):

| v1.0 dependency | v1.1 replacement |
|---|---|
| Business-verification API | Own verification (M-22): format and checksum, documents with own OCR, cross-matching, operator review, manual portal checks within terms |
| Logistics partner APIs | Own transporter network bidding through M-18 (M-24) |
| Maps and routing API | Own straight-line distance (RULE-G1), PostGIS radius search; self-hosted OSM routing later |
| Partner-held payment state, partner sandbox | Own ledger (§8.16) and own escrow simulator |
| Hosted object storage (Cloudflare R2 or similar) | Own filesystem storage; self-hosted S3-compatible server |
| Grafana Cloud, Sentry, Langfuse | Self-hosted OpenTelemetry collector, Prometheus, Loki, Grafana; own `model_call` tables and eval dashboards |
| Free-tier hosting (Oracle Always Free, Neon) | Commodity VM and plain managed Postgres (REL-06) |

## 4. Not yet allowed (need a REL entry first)

| Possible dependency | Needed for | Status |
|---|---|---|
| TReDS platforms, lenders | FR-FIN (Ph3) | Needs a REL entry before Ph3 work (OQ-12) |
| ONDC | Extra channel (Ph3) | Needs a REL entry (OQ-12) |
| Official-record verification API | Faster FR-TRUST-01 | Only if own verification proves too slow (OQ-12) |
| Cross-border payment aggregator | FR-PAY-08 (Ph4) | Will extend REL-01 when Ph4 starts |

## 5. Professional advisers

| Adviser | For | Phase | Engaged | Date |
|---|---|---|---|---|
| Company secretary / lawyer | Incorporation, founders' agreement, IP assignment (LEG-01) | Ph0 | | |
| Chartered accountant | GST and income-tax setup as an e-commerce operator; fee invoicing, including fees invoiced on direct-payment orders (LEG-04) | Ph1 (before the first paid order) | | |
| Lawyer (commercial / privacy) | Terms, dispute policy for unprotected orders, privacy notice review (LEG-06, LEG-08) | Ph1 | | |
