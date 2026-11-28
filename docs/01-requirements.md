# Handel Network — Requirements

| | |
|---|---|
| **Product** | Handel Network (see [`00-overview.md`](00-overview.md)) |
| **Version** | 1.1 |
| **Date** | 2026-11-28 |
| **Replaces** | v0.1.3 (Tech4Bharat 2026 hackathon requirements) |
| **Related** | [`02-specification.md`](02-specification.md) v1.1 · [`03-architecture.md`](03-architecture.md) v1.1 · [`04-implementation-plan.md`](04-implementation-plan.md) v1.1 · [`05-build-plan.md`](05-build-plan.md) · [`00-evidence.md`](00-evidence.md) · [`review-fixes.md`](review-fixes.md) · [`external-dependencies.md`](external-dependencies.md) |

### Change log

| Version | Changes |
|---|---|
| 0.1 – 0.1.3 | Hackathon requirements (problem statement 4.1): buying, quoting, reach, pooling, agentic, boundaries, operating conditions, privacy, field research, evaluation |
| **1.0** | **Business product.** Hackathon constraints (HC) and evaluation criteria (EV) retired. Field research (FD) replaced by evidence and validation (EVD). Added: business rules and trust charter (BIZ), catalogue (FR-CAT), requests and bids (FR-RFQ), seller agent (FR-SELL), subcontracting gigs (FR-GIG), compliance and competency (FR-TRUST), payments and escrow (FR-PAY), logistics (FR-LOG), finance (FR-FIN), quality and disputes (FR-DSP), accounts (FR-ACC), security (SEC), legal and regulatory (LEG), success metrics (KPI), phases. All design-review fixes V-01 to V-25 folded in. Existing IDs kept unchanged so code and tests still trace. |
| **1.1** | **Build-own policy.** Added BIZ-13 (proprietary core), NF-15 (offline-capable development), FR-PAY-09 (own ledger) and FR-PAY-10 (direct-payment proof and confirmation); relaxations REL-01 to REL-07 listed in §19. FR-TRUST-01 is own verification; FR-LOG-01/02 use Handel's own transporter network; FR-PAY-01, FR-PAY-06 and FR-PAY-07 put the own ledger and direct payments first, with partner escrow under REL-01; DT-06 lists only the relaxations in use. DT-07 and SEC-09 move to Ph0 (they are scheduled there in the build plan). §16 corrected to match the requirement rows; §18 recounted. |

---

## 1. Purpose and scope

This document lists what Handel must do. It says **what**, not **how**: behaviour belongs in the specification, technology in the architecture.

**In scope:** a business-to-business network for industrial goods and services, starting with metals, fasteners, industrial consumables and fabrication services in one cluster, and designed so that any goods category can be added by configuration.

**Out of scope:** sales to individual consumers; Handel holding inventory, lending its own money, or holding customer funds in its own account.

**Work order inside each phase:** meet every **Must**, then every **Should**, then consider **Could** items.

## 2. Sources

| Key | Source | Where |
|---|---|---|
| **PS** | Tech4Bharat 2026 problem statement 4.1, used now only as **problem evidence** (sections *Problem, Who, Today, Cost, Others, Hard, Boundaries, Field Q1–Q6, Money*) | Brochure, p. 10 |
| **EVD** | Evidence register: desk research, public online cases, pilot data | [`00-evidence.md`](00-evidence.md) |
| **PLAN** | Business plan decisions, 2026-11-28 (products A–J, trust charter, fee model, phases) | [`00-overview.md`](00-overview.md) |
| **REV** | Design review findings V-01 to V-25 | [`review-fixes.md`](review-fixes.md) |
| **BOP** | Build-own policy, 2026-11-28: Handel's own code and data do the work; outside services only under REL-01 to REL-07 | §19, [`external-dependencies.md`](external-dependencies.md) |
| **LAW-DPDP** | Digital Personal Data Protection Act, 2023, and its Rules | Government of India |
| **LAW-PA** | RBI Master Direction on Regulation of Payment Aggregators (2025, updated 11 Nov 2026), including escrow account rules | rbi.org.in |
| **LAW-PACB** | RBI regulation of Payment Aggregators – Cross Border (PA-CB) | rbi.org.in |
| **LAW-TAX** | GST provisions for e-commerce operators and income-tax TDS on e-commerce payments | To be confirmed by a chartered accountant before the first paid transaction (OQ-02) |
| **LAW-CALL** | TRAI/DoT rules on commercial calls | Telecom regulator; provider compliance pages |

## 3. Conventions

**Priority**
- **Must:** required for the phase it is tagged with. Without it the phase isn't done.
- **Should:** expected in that phase; can slip one phase with a recorded reason.
- **Could:** considered only after the phase's Musts and Shoulds are met.

**Phase tags:** **Ph0** Foundation · **Ph1** Cluster MVP · **Ph2** Gigs and trust · **Ph3** Scale · **Ph4** Cross-border. A requirement applies from its phase onward.

**ID prefixes**

| Prefix | Group | Prefix | Group |
|---|---|---|---|
| BIZ | Business rules and trust charter | FR-TRUST | Compliance and competency |
| ST | Stakeholders | FR-PAY | Payments and escrow |
| FR-BUY | Buying (buyer agent) | FR-LOG | Logistics |
| FR-QUO | Costing and quoting | FR-FIN | Finance |
| FR-MKT | Reaching buyers | FR-DSP | Quality and disputes |
| FR-POOL | Buying together | FR-ACC | Accounts and organisations |
| FR-CAT | Catalogue marketplace | AG | Agentic behaviour |
| FR-RFQ | Open requests and bids | BD | Boundaries |
| FR-SELL | Seller agent | NF | Non-functional |
| FR-GIG | Subcontracting gigs | DT | Data, consent and privacy |
| SEC | Security | LEG | Legal and regulatory |
| EVD | Evidence and validation | KPI | Success metrics |
| REL | Allowed relaxations (outside services) | | |

**Retired IDs** (kept here so old references resolve): HC-01 to HC-08 (hackathon constraints), EV-T1 to EV-T4 and EV-E1 to EV-E5 (judging criteria), FD-01 to FD-08 (replaced by EVD-01 to EVD-06; see §14).

**AC** means acceptance criteria: the testable condition that shows a requirement is met.

## 4. Problem summary

Small industrial businesses lose money at every step of the supply chain (PS, EVD):

| ID | Problem | Where it hurts |
|---|---|---|
| P-01 | Rates come by phone and chat and are compared on paper; hidden freight, credit and tax costs | Overpaying for material |
| P-02 | Quotes to buyers worked out by rule of thumb; slow quotes | Loss-making orders; bids and exports lost |
| P-03 | Most business from a few local buyers | Dependence and weak bargaining power |
| P-04 | Idle machines while other units turn away work | Wasted capacity |
| P-05 | Orders too large for one unit | Lost large contracts |
| P-06 | No way to know whether a new counterparty can deliver; fake listings | Fraud, failed orders |
| P-07 | Advance-payment risk; delayed payments | Stuck working capital |
| P-08 | High freight on small loads; empty return trips | Logistics cost |
| P-09 | Surplus stock and offcuts with no buyer | Dead capital |
| P-10 | Specs mismatched between buyer and shop floor | Rework, disputes |

Existing platforms either sell leads (directories), act as the seller or lender themselves (procurement platforms), or keep the buyer relationship (contract-manufacturing aggregators). None gives a small business **its own agent** that links buying, quoting, capacity and trust, and is paid the same whoever wins (PLAN).

## 5. Stakeholders

| ID | Stakeholder | Role relative to Handel |
|---|---|---|
| ST-01 | **Unit owner** | Primary user. Raises needs, approves awards, quotes, payments and limits. Can be a buyer, seller, maker or all three |
| ST-02 | **Suppliers and traders** | List goods, answer requests, bid, post deals, fulfil orders |
| ST-03 | **Buyers** | Industrial buyers, factories and shops (businesses only). Order from listings, post requests, send enquiries |
| ST-04 | **Transporters and logistics partners** | Quote and carry freight; part of landed cost |
| ST-05 | **Industrial associations and clusters** | Onboarding channel; partner for pooling, referrals and analytics |
| ST-06 | **Job-work units and neighbouring units** | Bid on gigs; join pools; send and receive referrals |
| ST-07 | **Local operator** | Paid helper who onboards and assists units in person (formerly JanAI Café operator) |
| ST-08 | **Escrow and payment partner** | RBI-authorised payment aggregator or bank that holds and moves funds |
| ST-09 | **Finance partners** | TReDS platforms, NBFCs and banks |
| ST-10 | **Verification sources** | GST, PAN, Udyam and MCA records and the services that query them |
| ST-11 | **Handel operations** | Dispute desk, compliance review, support and grievance officer |

## 6. Business rules and trust charter (BIZ)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| BIZ-01 | Handel's fee on a deal is the **same whichever competing seller wins**. | For any request, the fee for every eligible offer is identical, or falls in the same wide value slab defined in the published fee schedule. | Must | Ph1 |
| BIZ-02 | **Fees never enter an agent's ranking or recommendation.** | The ranking function takes no fee input; an architecture test enforces it. | Must | Ph0 |
| BIZ-03 | **No paid ranking.** Promoted listings, if offered, are labelled "Promoted" and never appear as, or inside, an agent's recommendation. | No code path lets payment change an agent's rank; promoted items are labelled wherever shown. | Must | Ph1 |
| BIZ-04 | **Handel never trades.** It holds no inventory and is never the buyer or seller in a deal on the network. | No order has Handel as buyer or seller of goods; Handel invoices only its own fees. | Must | Ph1 |
| BIZ-05 | **Handel never holds customer funds in its own account** and never lends from its own balance sheet. Funds are held by an escrow partner (FR-PAY-01). | Every inbound payment lands in a partner escrow account; Handel's accounts receive only its fees. | Must | Ph1 |
| BIZ-06 | Every recommendation and every score is **explainable** in plain words, with its inputs. | Any ranked offer and any score can be expanded to its inputs and sources (see NF-09). | Must | Ph0 |
| BIZ-07 | Every score entry can be **disputed** by the party it concerns. | A dispute can be raised on any score entry and gets a recorded outcome (FR-TRUST-07). | Must | Ph2 |
| BIZ-08 | A **person approves every award and every payment release** that isn't automatic under terms both parties agreed in advance. | See BD-02, FR-PAY-03. | Must | Ph0 |
| BIZ-09 | **Bids are confidential.** No party sees another's identity or price. | See RULE-B3; tested on every outbound message. | Must | Ph0 |
| BIZ-10 | **Data is never sold.** Any data product (price index, analytics) is anonymised, aggregated and based on consent. | See DT-08. Data products exist only behind consent flags. | Must | Ph3 |
| BIZ-11 | Any **referral or partner fee** Handel earns (finance, logistics, escrow handling) is shown to the user before they choose. | The fee and who pays it appear on the screen where the user picks the partner. | Must | Ph1 |
| BIZ-12 | **Business-to-business only.** Every account is a business (GSTIN, Udyam or other business proof). | Onboarding rejects accounts without business proof (FR-TRUST-01). | Must | Ph1 |
| BIZ-13 | **Proprietary core.** Handel's core behaviour (rules engines, agents, workflows, scores, ledger, catalogue, network) is Handel's own code on infrastructure Handel controls, and all business data lives in Handel's own database. Outside services are used only under the relaxations REL-01 to REL-07 (§19), each behind a port with an in-memory fake, holding no business logic and no only copy of business data. | Every outside call goes through a port listed in `external-dependencies.md`; an architecture test fails if a vendor SDK is imported outside its own adapter; the full stack runs with no external keys (NF-15). | Must | Ph0 |

## 7. Functional requirements

### 7.1 Buying: the buyer agent (FR-BUY)

| ID | Requirement | Source | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|---|
| FR-BUY-01 | The owner raises a purchase need once (goods, specification, quantity, date needed) instead of calling suppliers one by one. | PS Problem | One request reaches every selected supplier. The owner makes no supplier calls. | Must | Ph0 |
| FR-BUY-02 | Handel asks suppliers for quotes through channels they already use, or can join in one step. | PS Today | A supplier can respond without installing anything or creating an account. A supplier who doesn't join is handled by owner relay. | Must | Ph0 |
| FR-BUY-03 | Handel accepts quotes in **unstructured, multilingual** form: free text, voice and images of handwritten or printed quotes. | PS Hard | Each becomes a structured quote (item, rate, unit, quantity, taxes, freight, payment terms, validity, delivery date). Missing fields are marked missing, not guessed. Extracted values pass SEC-01. | Must | Ph0 |
| FR-BUY-04 | Handel converts every quote to a comparable **landed cost**, including transport, loading, taxes, payment and credit terms, and delivery timing. | PS Others, Field Q2 | Each quote shows a landed cost per unit with every component listed. Assumed values are labelled as assumptions. | Must | Ph0 |
| FR-BUY-05 | Handel ranks quotes and recommends one, with reasons the owner can understand. | PS Today | A ranked shortlist with a plain-language reason for each position. | Must | Ph0 |
| FR-BUY-06 | Handel follows a purchase from start to award: pending replies, follow-ups and deadline. | PS Problem | Each purchase has a visible status at every point until awarded or cancelled. | Must | Ph0 |
| FR-BUY-07 | Handel accounts for **price volatility**: every quote carries its date and validity, and stale quotes are flagged or refreshed. | PS Hard | No expired quote is ranked without a warning. | Must | Ph0 |
| FR-BUY-08 | Handel makes suppliers **compete**: downward bidding rounds and negotiation, always within the owner's limits (BD-01). | PS Boundaries | Suppliers can lower offers in at least one round. Every counter-offer is within limits, truthful and logged. Default feedback is a rank band only (SEC-11). | Should | Ph1 |
| FR-BUY-09 | Handel can bring in suppliers beyond the owner's usual contacts. | PS Problem | Network suppliers outside the owner's book can be added, with their source and verification level shown. | Should | Ph1 |
| FR-BUY-10 | Handel records the time and effort spent on each purchase. | PS Field Q1 | Time per purchase and suppliers contacted can be reported. | Should | Ph0 |
| FR-BUY-11 | Suppliers can offer **deals** (surplus lots, lump-sum offers), matched to buyers who need them. | PS Problem | A deal reaches only buyers with a matching need or opt-in; a buyer can respond within their own ceiling. | Should | Ph1 |
| FR-BUY-12 | Handel **benchmarks** each quote against reference prices. | PS Problem | Each recommendation shows a dated reference price and its source (DT-08 applies). | Should | Ph3 |
| FR-BUY-13 | Handel asks **transporters for freight quotes** when goods aren't delivered, and uses the best one in landed cost. | PS Others | For ex-yard offers, at least one freight quote is requested; landed cost shows whether freight is quoted or estimated. | Should | Ph2 |
| FR-BUY-14 | The owner can protect **relationship suppliers** from bidding rounds while still comparing their quotes. | PS Others | Each supplier is "compete" or "relationship"; relationship suppliers get no rank-feedback rounds. | Should | Ph1 |
| FR-BUY-15 | The agent ranks by an **optimality score**, not price alone: landed cost, delivery time, supplier reliability, distance, credit terms and risk. The buyer can change the weights. | PLAN | The shortlist shows each factor's contribution; changing a weight re-ranks and explains the change. | Must | Ph1 |
| FR-BUY-16 | The buyer sets a **decision deadline**; the agent collects and compares offers until then, then presents the shortlist. | PLAN | Offers arriving after the deadline are flagged *late* and ranked below on-time offers unless the buyer says otherwise. | Must | Ph1 |
| FR-BUY-17 | The buyer's chosen **fulfilment mode** (door delivery, pickup, own vehicle) changes landed cost accordingly. | PLAN | Landed cost for each offer is shown per available fulfilment mode. | Must | Ph1 |

### 7.2 Costing and quoting (FR-QUO)

| ID | Requirement | Source | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|---|
| FR-QUO-01 | Handel accepts buyer enquiries, including **vague specifications** (text, voice, photos of drawings or samples). | PS Hard | Each enquiry becomes a structured job description; unclear points are listed. | Must | Ph0 |
| FR-QUO-02 | Handel maps the enquiry to **what the shop floor can actually produce**. | PS Hard | A capability profile exists (machines, processes, materials, capacity). Infeasible or ambiguous work is flagged and clarifying questions drafted. | Must | Ph0 |
| FR-QUO-03 | Handel builds a cost estimate from current material rates, process cost, scrap, overhead, freight and margin. | PS Problem | An itemised cost sheet in which every line traces to its input and the input's date. | Must | Ph0 |
| FR-QUO-04 | Handel warns before any quote **below cost**. | PS Cost | A quote below computed cost is always flagged before it can be sent. | Must | Ph0 |
| FR-QUO-05 | The owner approves every quote before it goes to a buyer (BD-03). | PS Boundaries | No quote is sent without a recorded owner approval. | Must | Ph0 |
| FR-QUO-06 | Handel shows a floor and a target price. | PS Cost | Every cost sheet shows both. | Should | Ph0 |
| FR-QUO-07 | Handel compares a job's actual result with its quote, to improve future costing. | PS Field Q4 | Actual cost can be recorded against quoted cost and the difference reported. | Should | Ph1 |
| FR-QUO-08 | Handel **derives the unit's cost rates** (machine-hour, labour, overhead) from what the owner has: power bill, wages, rent, machine list and past jobs. | PS Today | An owner who doesn't know their machine-hour rate still gets a cost sheet; each rate shows its working. | Must | Ph0 |
| FR-QUO-09 | Process cost comes from a **deterministic process-time model** per operation (cutting, bending, punching, welding and others), with inputs taken from the drawing or the owner, never computed by an LLM. | REV V-24 | Every process line shows its operation inputs (e.g. cut length, pierces, bends), the speed or time table used and its version. | Must | Ph0 |
| FR-QUO-10 | The rate builder separates a power bill's **fixed or demand charges** from **energy charges**: energy goes into the per-hour power cost, fixed charges into overhead. | REV V-24 | With bill line items, the tariff uses energy charges ÷ kWh. Without them, the total is used and labelled *assumed*. | Must | Ph0 |
| FR-QUO-11 | The owner's costed quote can be exported as an **editable spreadsheet and a PDF** in the unit's name. | PLAN (firm practice) | Both formats are produced from the same cost sheet; edits in the spreadsheet don't change Handel's record. | Should | Ph0 |

### 7.3 Reaching buyers (FR-MKT)

| ID | Requirement | Source | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|---|
| FR-MKT-01 | Handel helps a unit **win work beyond its usual few buyers**. | PS Problem, PS Cost | The unit receives enquiries from at least one source outside its existing buyers (network requests, gigs or referrals) and can answer with a costed quote quickly enough to bid. | Must | Ph1 |
| FR-MKT-02 | Handel records where each enquiry came from. | PS Field Q5 | The source of each enquiry can be reported. | Should | Ph0 |
| FR-MKT-03 | **Capacity referral:** when a unit can't make a job or is full, Handel can offer it to matching units, with consent from both sides. | PS Problem, PS Others | A declined enquiry can be referred; the receiver sees only what the referring owner and buyer allow (DT-09). | Must | Ph1 |

### 7.4 Buying together (FR-POOL)

| ID | Requirement | Source | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|---|
| FR-POOL-01 | Neighbouring units can combine purchases of the same goods. | PS Field Q6 | Two or more units' needs merge into one request. | Should | Ph2 |
| FR-POOL-02 | Every participant sees how cost and quantity are split, and commits and pays only its own share. | PS Boundaries | Each unit sees the full split and approves its own share separately. | Should | Ph2 |

### 7.5 Catalogue marketplace (FR-CAT)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-CAT-01 | Sellers can **list goods** with category, specification, unit of measure, price slabs by quantity (from single packs to bulk), stock or lead time, and dispatch location. | A listing can be created by chat (voice, text or photo) or the web app and is searchable once approved. | Must | Ph1 |
| FR-CAT-02 | Categories are **configuration, not code**: each category defines its specification fields, units and weight or conversion rules. | A new category is added without a code change; existing listings are unaffected. | Must | Ph1 |
| FR-CAT-03 | Buyers search and filter by category, specification, quantity, price, verification level and score. | Results update within NFS-06 targets. | Must | Ph1 |
| FR-CAT-04 | Results can be **ranked by distance** from the buyer's chosen delivery or pickup location. | Each result shows distance; distance is one input to the optimality score (FR-BUY-15). | Must | Ph1 |
| FR-CAT-05 | Before ordering, the buyer chooses **door delivery**, **pickup in person** or **own vehicle**, and sees the **total price for each option** (goods, freight or loading, charges, taxes). | No order can be placed without a total for the chosen mode. | Must | Ph1 |
| FR-CAT-06 | **Small quantities** are supported (e.g. one box of 50 screws), with the cost of each fulfilment option shown so the buyer can pick pickup when delivery isn't worth it. | An order for a single pack can be placed and fulfilled by pickup or delivery. | Must | Ph1 |
| FR-CAT-07 | An order passes through clear states (placed, accepted, ready, dispatched or collected, delivered, inspected, closed) visible to both sides. | Every order shows its state and next step. | Must | Ph1 |
| FR-CAT-08 | The seller issues the **tax invoice** for the goods; Handel issues invoices only for its own fees (BIZ-04). | Each order links the seller's invoice; Handel's fee invoice is separate. | Must | Ph1 |
| FR-CAT-09 | **Promoted listings** (if offered) are labelled and kept out of agent recommendations (BIZ-03). | Label visible everywhere a promoted listing appears. | Could | Ph3 |

### 7.6 Open requests and bids (FR-RFQ)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-RFQ-01 | When nothing listed fits, a buyer can **post a request**: goods, specification, quantity, location, fulfilment mode and deadline. | A request can be posted by voice, text or photo and is confirmed by read-back before it goes out. | Must | Ph1 |
| FR-RFQ-02 | Handel **notifies matching suppliers**, nearest and best-scored first, within limits on how many are notified. | Only suppliers whose categories and service area match receive it; the number notified is recorded. | Must | Ph1 |
| FR-RFQ-03 | Suppliers bid **one all-inclusive figure** with its components: goods, delivery or loading, charges, GST and payment terms. | A bid without required components is incomplete and can't be ranked until completed. | Must | Ph1 |
| FR-RFQ-04 | Bids are **sealed**; no bidder sees another's identity or price (BIZ-09). | No outbound message or page exposes another bidder. | Must | Ph1 |
| FR-RFQ-05 | The buyer agent compares bids by the optimality score and presents a shortlist at the deadline (FR-BUY-15, FR-BUY-16). | Shortlist with reasons at the deadline. | Must | Ph1 |
| FR-RFQ-06 | An awarded bid becomes an **order** with the exact agreed terms, confirmed by both sides (RULE-A1). | The order carries the terms hash of the approved bid (SEC-02). | Must | Ph1 |
| FR-RFQ-07 | A request with too few bids can be extended once or widened, with the buyer's consent. | Extension or widening is recorded with consent. | Should | Ph1 |

### 7.7 Seller agent (FR-SELL)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-SELL-01 | A seller keeps a **rate card** (items, prices by quantity, validity) that the agent uses to answer requests. | Rate card can be updated by voice, text, photo of a price list, or spreadsheet upload. | Must | Ph1 |
| FR-SELL-02 | The seller agent can **answer matching requests automatically** within limits the seller sets (minimum price, maximum quantity, areas served); anything outside goes to the seller. | No automatic bid breaks a seller limit; each automatic bid is logged. | Must | Ph1 |
| FR-SELL-03 | Sellers can post **deals** for surplus stock, offcuts and dead stock (FR-BUY-11). | A deal reaches only matching buyers. | Should | Ph1 |
| FR-SELL-04 | Sellers manage orders (accept, set ready time, dispatch, record handover) from chat or the web app. | Every order state change by the seller is possible in both. | Must | Ph1 |
| FR-SELL-05 | A seller can see their own score, its reasons and how to improve it (BIZ-06). | Score page lists each contributing entry. | Should | Ph2 |

### 7.8 Subcontracting gigs (FR-GIG)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-GIG-01 | A unit can **post a job** for industrial services (laser or plasma cutting, bending, punching, machining, welding, coating and others) with drawing, material, quantity, tolerances and deadline. | A job can be posted from chat or the web app with attachments. | Must | Ph2 |
| FR-GIG-02 | Drawings are read into a **structured spec** (operations, dimensions, material, quantities); unclear points are listed for the poster to confirm. | Poster confirms the spec before the job is published. | Must | Ph2 |
| FR-GIG-03 | The job states who supplies the material (**free-issue** by the poster, or by the job-work unit). | Material responsibility is a required field and appears in the terms. | Must | Ph2 |
| FR-GIG-04 | Only units whose **verified capability** matches every required operation can bid (RULE-F2). | Units lacking any operation never see the job as biddable. | Must | Ph2 |
| FR-GIG-05 | Gigs run on **milestones** (e.g. material received, first-piece approval, dispatch, acceptance), each with its own payment release (FR-PAY-04). | Each milestone has evidence and an approval record. | Must | Ph2 |
| FR-GIG-06 | **First-piece approval**: production beyond the first piece waits for the poster's approval when the job requires it. | Milestone blocked until approval is recorded. | Should | Ph2 |
| FR-GIG-07 | A large job can be **split across units** under a lead unit, with each unit's share, terms and payment shown to all parties. | Each sub-award has its own approval and milestones. | Could | Ph3 |
| FR-GIG-08 | The buyer-side poster gets the drawing title block and identity removed when a job is shown to bidders, unless they choose otherwise (DT-09). | Bidders see the redacted drawing by default. | Must | Ph2 |

### 7.9 Compliance and competency (FR-TRUST)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-TRUST-01 | Every account passes **Handel's own business identity checks**, for buyers and sellers alike: GSTIN and PAN format and checksum validation; uploaded documents read by Handel's own OCR and extraction; name and address cross-matched across documents; operator review in the console; site or video verification; and manual checks of official public portals by operators, within those portals' terms (no scraping). An official-record API would need its own REL entry first. | Each account shows which checks passed, how (checksum, document, operator, site, portal), who checked and when. | Must | Ph1 |
| FR-TRUST-02 | Profiles carry a **verification level** (self-declared, document-verified, site-verified), shown wherever the unit appears. | Level shown on every listing, bid and gig. | Must | Ph1 |
| FR-TRUST-03 | **Capability and capacity** (machines, processes, sizes, monthly capacity) can be verified by documents, photos or video, or a site visit by a local operator. | Each capability line shows how it was verified. | Must | Ph2 |
| FR-TRUST-04 | **Scores are built only from completed transactions on the network**: on-time delivery, spec accuracy, disputes and their outcomes, response rate, and payment behaviour for buyers. | Every score component links to the transactions behind it. | Must | Ph2 |
| FR-TRUST-05 | **New units** are labelled "new" and are not penalised for having no history. | A unit with no history has no score, not a low score. | Must | Ph2 |
| FR-TRUST-06 | Withdrawing after winning, and other gaming patterns, are recorded and shown to future buyers (REV V-22). | A withdrawal after award appears in the supplier's record. | Must | Ph1 |
| FR-TRUST-07 | A party can **dispute** any score entry; the entry is marked "under review" until resolved (BIZ-07). | Each dispute has an owner, a deadline and a recorded outcome. | Must | Ph2 |
| FR-TRUST-08 | Verification is **re-checked periodically** (e.g. GST status) and on risk signals (changed bank account, sudden category change). | A failed re-check lowers the verification level and notifies the unit. | Should | Ph2 |
| FR-TRUST-09 | Accounts showing **fraud signals** (duplicate identities, proxy accounts, mismatched records) are held for review before they can transact. | Held accounts can't bid, list or receive payouts. | Must | Ph1 |

### 7.10 Payments and escrow (FR-PAY)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-PAY-01 | Every network order's money is recorded in **Handel's own ledger** (FR-PAY-09). Until escrow volume justifies a partner, the parties pay each other directly (FR-PAY-06, FR-PAY-10). When funds are held, they are held only in an **escrow account operated by an RBI-authorised payment aggregator or bank** (REL-01, BIZ-05, LEG-02). | No order payment passes through an account Handel controls; every order has a ledger book. | Must | Ph1 |
| FR-PAY-02 | Handel's role is to **instruct** the partner: when to release, refund or split, according to the order's agreed rules. | Every instruction is logged with the event that triggered it. | Must | Ph1 |
| FR-PAY-03 | Funds are released to the seller on **delivery confirmation plus the inspection window**, or earlier if the buyer accepts; a dispute pauses release (FR-DSP). | Release happens only under the agreed rule or a recorded approval. | Must | Ph1 |
| FR-PAY-04 | Gig payments are released **per milestone** (FR-GIG-05). | Each release references its milestone approval. | Must | Ph2 |
| FR-PAY-05 | Handel's fee is **deducted at release** according to the published schedule (BIZ-01) and invoiced separately. | Fee shown to both parties before the order is placed. | Must | Ph1 |
| FR-PAY-06 | Orders paid **directly between the parties** (UPI, bank transfer, or cash at pickup) are labelled "unprotected" and get no payment protection. This is the default until a REL-01 escrow partner is live. | Label shown at checkout and on the order; the ledger book is marked unprotected. | Must | Ph1 |
| FR-PAY-07 | Every payment event is **reconciled** daily: escrow orders against the partner's (or the own simulator's) statement, direct orders against the recorded proofs and confirmations. | Mismatches raise an alert and block further releases for that order. | Must | Ph1 |
| FR-PAY-08 | **Cross-border** payments go only through a partner authorised as a cross-border payment aggregator (LEG-03). | No cross-border flow without such a partner. | Must | Ph4 |
| FR-PAY-09 | Handel keeps its **own double-entry ledger** in integer paise for every order: amounts due, paid, held, released, refunded and fees (spec §8.16). Release rules RULE-E1 to RULE-E6 run on it whatever the payment mode. | Every journal balances; balances are derived, never stored; the database refuses unbalanced or edited journals. | Must | Ph1 |
| FR-PAY-10 | For a **direct payment**, the buyer uploads proof (UPI reference, bank slip or receipt photo) and the **seller confirms** receipt; only then does the ledger record the payment. | No direct payment is recorded without proof and the seller's confirmation. | Must | Ph1 |

### 7.11 Logistics (FR-LOG)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-LOG-01 | Handel gets **delivery quotes** from its **own transporter network**: transporters join as units and bid on freight requests through Handel's own request-and-bid flow (M-18). | Quote appears in the order's total for door delivery (FR-CAT-05). | Must | Ph1 |
| FR-LOG-02 | The buyer can **book** a network transporter through Handel and track the delivery through order states updated by the transporter. | Booking and tracking status visible on the order. | Should | Ph2 |
| FR-LOG-03 | For own-vehicle collection, the seller sets a **loading slot**, and the vehicle and driver details are shared with consent. | Slot and vehicle shown to both sides. | Should | Ph1 |
| FR-LOG-04 | Loads for pooled purchases can be **combined**; transporters can be offered **return loads**. | Combined or return-load offers reach matching transporters. | Could | Ph3 |
| FR-LOG-05 | Handel never owns vehicles; any logistics fee to Handel is fixed per booking and disclosed (BIZ-11). | Fee shown before booking. | Must | Ph1 |

### 7.12 Finance (FR-FIN)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-FIN-01 | Sellers can send eligible invoices to a **TReDS** platform for early payment, with consent. | Invoice data shared only after consent. | Could | Ph3 |
| FR-FIN-02 | Units can be **referred to lenders** for working capital, with consent; any referral fee is disclosed (BIZ-11). | Consent and disclosure recorded before data is shared. | Could | Ph3 |
| FR-FIN-03 | Transaction history shared with a lender is limited to what the unit selects. | The unit sees exactly what will be shared before confirming. | Must | Ph3 |

### 7.13 Quality and disputes (FR-DSP)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-DSP-01 | Each order and gig records **inspection terms**: what is checked, the inspection window and the evidence required (e.g. photos, weight slip, mill test certificate). | Terms are part of the agreed terms hash. | Must | Ph1 |
| FR-DSP-02 | **Proof of delivery** is captured at handover (photo, signature or code, weight where relevant). | Each delivered order has proof attached. | Must | Ph1 |
| FR-DSP-03 | Either party can **raise a dispute** within the inspection window, with evidence; release pauses (FR-PAY-03). | Dispute opens a case with deadlines for each side. | Must | Ph1 |
| FR-DSP-04 | Disputes are resolved by agreement, or by the Handel dispute desk under published rules, with **time limits** for each step. | Each dispute has a recorded outcome and resulting escrow instruction. | Must | Ph1 |
| FR-DSP-05 | Dispute outcomes feed both parties' scores (FR-TRUST-04). | Outcome appears in score history. | Must | Ph2 |

### 7.14 Accounts and organisations (FR-ACC)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| FR-ACC-01 | A unit has an owner and can add **users with roles** (delegate, accountant, dispatcher, operator) and limited permissions. | Each action checks the user's role (spec §4). | Must | Ph1 |
| FR-ACC-02 | A unit can have **several locations** (works, warehouses), each usable as delivery or dispatch point. | Distance and freight use the chosen location. | Should | Ph1 |
| FR-ACC-03 | A person's identity is linked across channels (chat apps, phone, web) by a verified phone number. | Same person recognised on each channel. | Must | Ph0 |

## 8. Agentic requirements (AG)

All **Must**, from Ph0.

| ID | Requirement | Acceptance criteria |
|---|---|---|
| AG-01 | **Pursues a goal over many steps** for its user. | One need runs from request to offers, comparison, shortlist and approval request without the user driving each step. |
| AG-02 | **Plans.** | Each case has an explicit, visible plan, updated as things change. |
| AG-03 | **Acts in external systems.** | The agent sends and receives messages, requests quotes, books logistics and instructs escrow itself, within approvals. |
| AG-04 | **Keeps memory** within and across cases. | Case history, supplier behaviour, prices and past quotes are kept and reused. |
| AG-05 | **Recovers when something fails.** | Each recovery scenario in spec M-12 is shown working. |
| AG-06 | **Seeks human approval** before any action involving money, legal commitment or personal data. | Awards, payments, quotes, referrals and data sharing wait for recorded approval. |
| AG-07 | Goes **well beyond answering questions.** | Users see actions the agent took for them, not just answers. |

## 9. Boundaries (BD)

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| BD-01 | Any negotiation stays within limits the user sets. | Must | Ph0 |
| BD-02 | **A person makes every award and every payment decision.** The agent never awards or pays on its own, except automatic releases under terms both parties approved in advance (FR-PAY-03). | Must | Ph0 |
| BD-03 | A quote or bid to another party is a commitment and goes out only after approval, or within limits the user pre-approved (FR-SELL-02). | Must | Ph0 |
| BD-04 | Personal data is shared only with approval. | Must | Ph0 |
| BD-05 | The agent never moves money itself; only the escrow partner does, on Handel's logged instruction. | Must | Ph1 |

## 10. Non-functional requirements (NF)

| ID | Requirement | Acceptance criteria | Priority | Phase |
|---|---|---|---|---|
| NF-01 | **Voice-first.** | Every core owner action can be done by voice. | Must | Ph0 |
| NF-02 | **Vernacular.** | The cluster's main language plus English at launch; more languages per cluster. | Must | Ph0 |
| NF-03 | Handles **mixed-language** input. | Mixed speech and text are understood. | Must | Ph0 |
| NF-04 | Usable with **limited literacy**. | Core tasks need no long reading; decisions have a voice summary and at most 4 buttons. | Must | Ph0 |
| NF-05 | Runs on **entry-level Android** phones. | Tested on a low-end device; web pages light enough for slow connections. | Must | Ph0 |
| NF-06 | Copes with **patchy connectivity**. | No loss of data or progress when the connection drops. | Must | Ph0 |
| NF-07 | Offers an **assisted path through a local operator** wherever documents, verification or physical presence are needed. | An operator can complete onboarding and verification steps for a unit; operator entries are labelled. | Must | Ph1 |
| NF-08 | Fits the owner's day. | Each interaction takes only a few minutes. | Should | Ph0 |
| NF-09 | **Explainable.** | Every figure and score can be traced to its inputs (BIZ-06). | Must | Ph0 |
| NF-10 | **Independent of any one channel.** | The same case runs over at least two channels without logic changes. | Should | Ph1 |
| NF-11 | **Web and app access** for listing, ordering, order management and dashboards, alongside chat. | Every FR-CAT, FR-RFQ and FR-SELL action is possible on the web app. | Must | Ph1 |
| NF-12 | **Availability.** | Production availability target and error budget defined and monitored (arch §12.3). | Must | Ph1 |
| NF-13 | **Cost per completed order** is measured and kept well below the fee earned on it. | `cost_per_completed_case` reported per task and per order type (REV V-25). | Must | Ph0 |
| NF-14 | **Scales cluster by cluster** without redesign. | Capacity plan in arch §11.3 holds at the next cluster's expected volume. | Should | Ph3 |
| NF-15 | **Offline-capable development.** The full stack (database, storage, api, worker) runs with no external keys, on in-memory fakes, Handel's own implementations and recorded fixtures. | `docker compose up` on a fresh clone with no `.env` reaches `/health/ready` = 200; CI makes no live external calls. | Must | Ph0 |

## 11. Data, consent and privacy (DT)

| ID | Requirement | Source | Priority | Phase |
|---|---|---|---|---|
| DT-01 | **Explicit consent** from every person whose data Handel processes. | LAW-DPDP | Must | Ph0 |
| DT-02 | Collect only the data the task needs. | LAW-DPDP | Must | Ph0 |
| DT-03 | **Simulated or sample data is clearly labelled** wherever shown. | PLAN | Must | Ph0 |
| DT-04 | An audit trail of every agent action and every approval. | AG-06, BD | Must | Ph0 |
| DT-05 | **DPDP compliance:** notice in the person's language; withdrawable consent; access, correction and erasure; named grievance contact; use only for the stated purpose. | LAW-DPDP | Must | Ph0 |
| DT-06 | Every **processor** that receives personal data is named in the notice, or personal data is scrubbed before it reaches it. Processors are only the relaxations in use (REL-01 to REL-07, `external-dependencies.md`), such as a hosted model or speech API, chat platforms, an SMS gateway, telephony, the infrastructure host and an escrow partner. Self-hosted services on Handel's own infrastructure are not third-party processors. | REV V-19, BOP | Must | Ph0 |
| DT-07 | Erasure works without breaking the audit chain: personal data in audit payloads is kept separately under a per-person key, and erasure deletes that key. | REV V-16 | Must | Ph0 |
| DT-08 | Cross-unit aggregates (benchmarks, price index) use at least 5 data points from at least 3 distinct units, exclude the requesting unit's own data, and are rounded. | REV V-17 | Must | Ph3 |
| DT-09 | Drawings shared with other units (referrals, gigs) have title blocks, logos and file metadata removed; the owner previews and approves exactly what is shared. If removal fails, only the structured spec is shared. | REV V-18 | Must | Ph1 |
| DT-10 | Retention periods are defined per data type and enforced automatically. | LAW-DPDP | Must | Ph1 |

## 12. Security (SEC)

| ID | Requirement | Source | Priority | Phase |
|---|---|---|---|---|
| SEC-01 | **Extracted values are verified deterministically** before use: each value must appear in its source span (text and transcripts); rate units are sanity-checked against the goods; GST, credit days and price ranges are checked against configured bounds. Failures trigger a confirmation question, never a silent correction. | REV V-04 to V-06 | Must | Ph0 |
| SEC-02 | Every approval is **bound to a hash of the exact terms** shown; any change before execution rejects it and asks again. | REV V-08 | Must | Ph0 |
| SEC-03 | Awards and releases above a user-set amount need a **step-up PIN**, not just a tap. | REV V-09 | Must | Ph1 |
| SEC-04 | Intents that change limits, suppliers, modes, margins or case state are **authenticated** on every channel (button confirmation from the verified identity, or PIN on calls). Raising a limit counts as exceeding it and needs approval. | REV V-10 | Must | Ph0 |
| SEC-05 | PIN lockout is **per user** (3 wrong tries locks for 30 minutes and notifies the user); PIN digits never reach recordings, transcripts, logs or traces. | REV V-11 | Must | Ph2 |
| SEC-06 | Quotes received by **owner relay** are labelled *sender unverified*; two-sided confirmation is marked not applicable for them. Relay tags are signed and bound to case and supplier. | REV V-12 | Must | Ph0 |
| SEC-07 | On calls, the spoken-output guard blocks **commitment phrases** as well as unchecked numbers; steps near an award use fixed wording. | REV V-13 | Must | Ph2 |
| SEC-08 | **Tenant isolation** is enforced in the database for every table with a unit ID; cross-unit features use a separate narrow role and read-only views. | REV V-14 | Must | Ph0 |
| SEC-09 | The audit hash chain is **anchored outside the database** at regular intervals, to a write-once location Handel controls, and can be verified against the signed anchors. | REV V-15 | Must | Ph0 |
| SEC-10 | Awards and order confirmations are **idempotent**; a duplicate message can never create a second award or order. | REV V-20 | Must | Ph0 |
| SEC-11 | Bid feedback defaults to a **rank band only**; an exact "price to beat" is an owner opt-in with a disclosure. | REV V-23 | Must | Ph1 |
| SEC-12 | Third-party text, speech and images are **data, never instructions**: the planner and intent classifier receive only structured fields. | REV V-07 | Must | Ph0 |
| SEC-13 | Webhooks and callbacks from partners (escrow, logistics, telephony, chat) are **signature-verified** before acting. | PLAN | Must | Ph1 |
| SEC-14 | Payout bank-account changes need step-up authentication and a cooling-off period before the next payout. | PLAN | Must | Ph1 |

## 13. Legal and regulatory (LEG)

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| LEG-01 | **Company and IP:** Handel is operated by an incorporated company; a signed founders' agreement covers equity, roles, vesting and code ownership; the IP position of work created during the hackathon, and of any reused code (e.g. DocuWing), is cleared in writing. | Must | Ph0 |
| LEG-02 | **Payments:** customer funds are held and moved only by an RBI-authorised payment aggregator or bank, under a written agreement (LAW-PA). | Must | Ph1 |
| LEG-03 | **Cross-border:** only through a partner authorised for cross-border payment aggregation (LAW-PACB), with export and import documentation handled by the parties. | Must | Ph4 |
| LEG-04 | **Tax:** Handel's obligations as an e-commerce operator (GST collection at source, income-tax deduction on payments it facilitates, invoicing of its fees) are set up with a chartered accountant **before the first paid transaction** (LAW-TAX). | Must | Ph1 |
| LEG-05 | **Marketplace model:** Handel holds no inventory and is never a party to the sale (BIZ-04). | Must | Ph1 |
| LEG-06 | **Terms:** published terms of use, seller and buyer terms, fee schedule, dispute policy, privacy notice and grievance officer. | Must | Ph1 |
| LEG-07 | **Calls:** outgoing calls follow LAW-CALL (disclosure, consent, business hours, own contacts only); calls to non-team numbers start only after the telephony provider confirms the use case. | Must | Ph2 |
| LEG-08 | **Data protection:** DT-05 and DT-06 are reviewed by counsel before public launch. | Must | Ph1 |

## 14. Evidence and validation (EVD)

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| EVD-01 | Keep an **evidence register** (`00-evidence.md`): desk research and public online cases, each with platform, date, link, what it shows, a reliability grade (A/B/C) with reason, and the problems and assumptions it bears on. Personal details are paraphrased and anonymised. Sources whose terms forbid this use are dropped and the drop is noted. | Must | Ph0 |
| EVD-02 | Label evidence honestly: desk research and online cases are never presented as interviews, field visits or pilot data. | Must | Ph0 |
| EVD-03 | Run a **pilot at a real unit** (a sheet-metal and fabrication firm connected to a founder), with consent and the relationship disclosed, feeding real quotes, rate-builder inputs and job actuals. | Must | Ph0 |
| EVD-04 | Measure AI quality against **ground truth written in advance**, on labelled pilot and test data (spec §14). | Must | Ph0 |
| EVD-05 | **Follow the money:** quantify savings and who gains, from pilot and cluster data. | Must | Ph1 |
| EVD-06 | Interview at least 20 owners and 10 suppliers in the launch cluster before Ph1's gate, and record findings against the assumptions (spec §17). | Should | Ph1 |

## 15. Success metrics (KPI)

| ID | Metric | Measured from |
|---|---|---|
| KPI-01 | Verified savings: effective landed cost of the award against the first quote received, and against the benchmark when available | Purchase cases |
| KPI-02 | Owner time per purchase and per costed quote | Case timelines |
| KPI-03 | Enquiry-to-quote time | Enquiry cases |
| KPI-04 | Repeat ordering: share of active units placing an order or award in each of the last 3 months | Orders |
| KPI-05 | Paid conversion and retention by plan | Billing |
| KPI-06 | On-time delivery and spec-accuracy rates across the network | Orders, gigs, disputes |
| KPI-07 | Dispute rate and median resolution time | Disputes |
| KPI-08 | Cost per completed order, by task and model | `model_call`, orders (NF-13) |
| KPI-09 | Cluster density: active buyers and sellers per category in each cluster | Accounts, orders |
| KPI-10 | Gig completion rate and first-piece approval rate | Gigs |

## 16. Phases at a glance

Each requirement applies from the phase it is tagged with. This table is generated from the rows above; if they disagree, the rows win.

| Phase | Must | Should | Could |
|---|---|---|---|
| **Ph0 Foundation** | BIZ-02, 06, 08–09, 13; FR-BUY-01–07; FR-QUO-01–05, 08–10; FR-ACC-03; AG-01–07; BD-01–04; NF-01–06, 09, 13, 15; DT-01–07; SEC-01–02, 04, 06, 08–10, 12; LEG-01; EVD-01–04 | FR-BUY-10; FR-QUO-06, 11; FR-MKT-02; NF-08 | — |
| **Ph1 Cluster MVP** | BIZ-01, 03–05, 11–12; FR-BUY-15–17; FR-MKT-01, 03; FR-CAT-01–08; FR-RFQ-01–06; FR-SELL-01–02, 04; FR-TRUST-01–02, 06, 09; FR-PAY-01–03, 05–07, 09–10; FR-LOG-01, 05; FR-DSP-01–04; FR-ACC-01; BD-05; NF-07, 11–12; DT-09–10; SEC-03, 11, 13–14; LEG-02, 04–06, 08; EVD-05 | FR-BUY-08–09, 11, 14; FR-QUO-07; FR-RFQ-07; FR-SELL-03; FR-LOG-03; FR-ACC-02; NF-10; EVD-06 | — |
| **Ph2 Gigs and trust** | BIZ-07; FR-GIG-01–05, 08; FR-TRUST-03–05, 07; FR-PAY-04; FR-DSP-05; SEC-05, 07; LEG-07 | FR-BUY-13; FR-POOL-01–02; FR-SELL-05; FR-GIG-06; FR-TRUST-08; FR-LOG-02 | — |
| **Ph3 Scale** | BIZ-10; FR-FIN-03; DT-08 | FR-BUY-12; NF-14 | FR-CAT-09; FR-GIG-07; FR-LOG-04; FR-FIN-01–02 |
| **Ph4 Cross-border** | FR-PAY-08; LEG-03 | — | — |

## 17. Open questions

| ID | Question | Resolved by |
|---|---|---|
| OQ-01 | Which industrial cluster launches first, and which categories within it | Founders, from EVD-03 and EVD-06 |
| OQ-02 | Exact GST and income-tax obligations for Handel's fee and escrow flows | Chartered accountant (LEG-04) |
| OQ-03 | Escrow partner choice, fees and release-instruction API | Partner evaluation (`accounts.md`) |
| OQ-04 | Languages of the launch cluster | EVD-06 |
| OQ-05 | Fee schedule: value slabs and subscription tiers | Pricing tests in Ph1 |
| OQ-06 | Which verification services to use for GST, PAN, Udyam and MCA checks | Partner evaluation |
| OQ-07 | Whether owners trust an agent to negotiate, and within what limits | EVD-06, pilot |
| OQ-08 | Which chat apps owners and suppliers will actually use | EVD-06 |
| OQ-09 | IP position of hackathon-period work under the organisers' published terms | LEG-01 |
| OQ-10 | Which open-weight LLM and Indic ASR/TTS models meet spec §14 targets, under licences that allow commercial use | Self-hosted model spike (build plan §7) |
| OQ-11 | GPU sizing and hosting for self-hosted models in an Indian region | Self-hosted model spike |
| OQ-12 | Whether finance (FR-FIN), ONDC and any official-record verification API need new REL entries, and on what terms | Before Ph3 work starts |
| OQ-13 | Which official public portals operators may check by hand, and what each portal's terms allow | Operator playbook for W1.7 |

## 18. Summary

| Group | Must | Should | Could |
|---|---|---|---|
| BIZ | 13 | 0 | 0 |
| FR-BUY | 10 | 7 | 0 |
| FR-QUO | 8 | 3 | 0 |
| FR-MKT | 2 | 1 | 0 |
| FR-POOL | 0 | 2 | 0 |
| FR-CAT | 8 | 0 | 1 |
| FR-RFQ | 6 | 1 | 0 |
| FR-SELL | 3 | 2 | 0 |
| FR-GIG | 6 | 1 | 1 |
| FR-TRUST | 8 | 1 | 0 |
| FR-PAY | 10 | 0 | 0 |
| FR-LOG | 2 | 2 | 1 |
| FR-FIN | 1 | 0 | 2 |
| FR-DSP | 5 | 0 | 0 |
| FR-ACC | 2 | 1 | 0 |
| AG | 7 | 0 | 0 |
| BD | 5 | 0 | 0 |
| NF | 12 | 3 | 0 |
| DT | 10 | 0 | 0 |
| SEC | 14 | 0 | 0 |
| LEG | 8 | 0 | 0 |
| EVD | 5 | 1 | 0 |
| **Total** | **145** | **25** | **5** |

## 19. Allowed relaxations (REL)

Handel builds its core in-house (BIZ-13). An outside service may be used only where law or physics requires it, and only as listed here. Every relaxation sits behind a **port**, has an **in-memory fake** (and an in-house fallback where stated), keeps **no business logic** and **no only copy of business data** outside Handel, sends the **minimum data** needed, and is recorded with an exit plan in [`external-dependencies.md`](external-dependencies.md). Anything else needs a new REL entry with a reason before it is used.

| ID | Relaxation | Why it can't be in-house | Constraint |
|---|---|---|---|
| REL-01 | Holding and moving customer money through a bank or an RBI-authorised payment aggregator | Holding customer funds needs RBI authorisation | Until escrow volume justifies a partner, orders are paid directly between the parties and recorded in the own ledger, labelled unprotected (FR-PAY-06, FR-PAY-10). The `payments` port and the own escrow simulator exist now, so a partner plugs in without changes elsewhere. Handel never receives customer funds (BIZ-05). |
| REL-02 | Language model through a hosted API (currently Claude) | Training a frontier model in-house isn't feasible | Target: a self-hosted open-weight model behind an OpenAI-compatible server. The hosted API stays an adapter until the eval harness shows the self-hosted model meets each task family's target at acceptable cost. Redact and minimise (arch §10.3). |
| REL-03 | Speech (STT/TTS) through a hosted API | Same, for Indian-language speech | Target: self-hosted open Indic ASR and TTS models with licences that allow commercial use. Hosted speech stays an adapter and fallback. Text-only always works. |
| REL-04 | Message delivery on Telegram (and WhatsApp later) | Users are on these apps | Handel's own web app / PWA is the primary interface; chat apps only deliver messages. All conversation state stays in Handel. |
| REL-05 | Phone OTP and SMS through an SMS gateway; transactional email through a relay | Telecom delivery needs a licensed operator; self-run mail isn't deliverable | Codes are generated and checked by Handel; login is confirmed through the verified Telegram identity or an email magic link first. Gateway behind the `otp` and `notify` ports. |
| REL-06 | Commodity infrastructure: cloud VMs, managed Postgres, a domain and TLS | Running data centres isn't the business | Containers only; no vendor-specific queues, functions or databases. Data stays in an Indian region. |
| REL-07 | Phone calls through a telephony provider (Ph2 or later) | Telephony needs a licensed operator | Off by default behind `calls_enabled` and the `calls` flag; only if the measured go/no-go passes. Not part of the core. |
