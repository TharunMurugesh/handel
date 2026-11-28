# Handel Network — Product Overview

| | |
|---|---|
| **Product** | Handel Network |
| **Version** | 1.1 |
| **Date** | 2026-11-28 |
| **Status** | Business product. Replaces the Tech4Bharat 2026 hackathon scope (docs v0.1–v0.3). |
| **Read next** | [`01-requirements.md`](01-requirements.md) → [`02-specification.md`](02-specification.md) → [`03-architecture.md`](03-architecture.md) → [`04-implementation-plan.md`](04-implementation-plan.md) → [`05-build-plan.md`](05-build-plan.md) |

---

## 1. What Handel is

**An industrial B2B network in which every business has its own loyal AI agent.** Buyers, sellers and subcontractors find each other, agree terms and get paid safely in one place. Handel earns the same fee whoever wins a deal, so its agents have no reason to favour anyone.

> *Marketplaces work for the platform. Handel works for you.*

**Built in-house.** Handel's value is its own code and its own data: the rules engines, agents, workflows, scores, ledger, catalogue and network run on infrastructure Handel controls, and all business data stays in Handel's own database (BIZ-13). Verification, logistics, the payments ledger, distance, audit anchoring, storage and observability are Handel's own. Outside services are used only where law or physics requires it, as seven listed relaxations (REL-01 to REL-07): a licensed partner to hold customer money once escrow volume justifies it, hosted model and speech APIs until self-hosted open models pass the evals, chat apps to deliver messages, SMS and email delivery, commodity hosting, and phone calls later. Each sits behind a port with an in-memory fake and an exit plan ([`external-dependencies.md`](external-dependencies.md)), and the whole stack runs offline for development (NF-15).

## 2. Who it serves

| Who | What Handel does for them |
|---|---|
| **Small factories** (5–50 workers) | Buys raw material at true landed cost, costs quotes to their buyers, warns before a loss, finds subcontractors, refers jobs it can't take |
| **Suppliers and traders** | Keeps rate cards live, answers requests automatically within limits, sells surplus stock, gets paid through escrow |
| **Industrial buyers and shops** | Find nearby verified suppliers for any quantity, from one box of screws to truckloads, with delivery, pickup or own-vehicle loading |
| **Job-work units** | Win subcontracting gigs (cutting, bending, laser, machining, welding, coating) that match their verified machines |
| **Associations and clusters** | Pooled buying, referrals and cluster analytics |

## 3. Products

| | Product | One line |
|---|---|---|
| A | Catalogue marketplace | Listings from small packs to bulk, ranked by distance, with delivery, pickup or own vehicle |
| B | Requests and bids | Post what you need; nearby suppliers bid one all-inclusive price |
| C | Buyer agent | Collects offers, computes landed cost, ranks by an optimality score, negotiates within limits; a person approves |
| D | Seller agent | Rate cards, automatic replies within limits, surplus deals |
| E | Subcontracting gigs | Industrial job work matched to verified capability, paid by milestone |
| F | Compliance and competency agent | Handel's own identity and capacity checks; scores built only from completed orders |
| G | Payments and escrow | Handel's own ledger for every order; direct payments first, labelled unprotected; a licensed escrow partner holds funds once volume justifies it, under Handel's release rules |
| H | Logistics | Handel's own transporter network: transporters bid on freight requests, bookings and tracking through order states, combined loads, return trips |
| I | Finance | TReDS and lender partners, with consent and disclosed fees |
| J | Quality and disputes | Inspection terms, proof at delivery, dispute desk |

## 4. Trust charter

These are product requirements (`01-requirements.md` §6, BIZ-01 to BIZ-12), not marketing.

1. **The same fee whoever wins.** Fees never enter an agent's ranking.
2. **No paid ranking.** Promoted listings, if any, are labelled and never shown as agent recommendations.
3. **Handel never trades.** No inventory, no lending from its own balance sheet, no customer money in its own account.
4. **Every recommendation is explainable, and every score can be disputed.**
5. **A person approves every award and every payment.**
6. **Bids stay confidential.**
7. **Data is used only with consent, and never sold.**

## 5. Scope

- **Launch scope:** industrial goods (metals including MS, SS, brass and aluminium; fasteners; industrial consumables and tools) and fabrication services, in one industrial cluster.
- **Built for any category.** Catalogue, requests, scoring and payments are category-neutral, so new categories are configuration.
- **Business-to-business only.** Every buyer is a business. Consumer sales are out of scope.

## 6. Phases

| Phase | Focus |
|---|---|
| **Ph0 Foundation** | Company and IP, review fixes, buyer agent (buy loop and quoting) piloted at one unit |
| **Ph1 Cluster MVP** | Seller agent, requests and bids, catalogue with distance ranking, own ledger with direct payments (escrow simulator on staging), own verification, transporter network quotes |
| **Ph2 Gigs and trust** | Subcontracting gigs, competency scores, transporter booking and tracking, phone calls (REL-07, after the go/no-go) |
| **Ph3 Scale** | More clusters and categories, partner escrow if volume justifies it (REL-01), finance partners and ONDC connection (each needs a REL entry first, OQ-12), price index |
| **Ph4 Cross-border** | Exports through a licensed cross-border payment partner |

Details: [`04-implementation-plan.md`](04-implementation-plan.md).

## 7. Document map

| Document | Says |
|---|---|
| `00-overview.md` | This page |
| `00-evidence.md` | Problem evidence: desk research, public online cases, pilot data |
| `01-requirements.md` | **What** Handel must do, with IDs and priorities |
| `02-specification.md` | **How it behaves**: modules, workflows, rules, data, messages |
| `03-architecture.md` | **How it's built**: components, runtime, AI, security, deployment |
| `04-implementation-plan.md` | **When**: phases, gates and status |
| `review-fixes.md` | Design-review findings V-01 to V-25 and where each is now specified |
| `05-build-plan.md` | Task-level build plan: epics, tasks, sprints, critical path |
| `external-dependencies.md` | Relaxations REL-01 to REL-07: what leaves Handel, ports, fakes, fallbacks, exit plans, accounts (no secrets) |
| `licenses.md` | Licence of every dependency, service and model, and the licence policy |
| `cleanup-report.md` | v1.1 repository cleanup: before and after, with commits |
| `review-open-items.md` | Open items that need a decision or a check |
| `accounts.md` | Pointer to `external-dependencies.md` |

## 8. Glossary

| Term | Meaning |
|---|---|
| **Unit** | A business on Handel: factory, supplier, trader, job-work unit or buying shop |
| **Owner** | The person who controls a unit's account and approves its commitments |
| **Landed cost** | Everything a buyer actually pays per unit of goods: price, freight, charges, tax not recoverable, and cost of money for payment terms |
| **Optimality score** | The buyer agent's ranking of offers on landed cost, delivery time, reliability, distance, credit and risk, with weights the buyer controls |
| **Case** | Any tracked piece of work: purchase, request, order, enquiry, gig, pool, referral, dispute |
| **Cluster** | Businesses in one industrial area, onboarded together so network features work |
| **Local operator** | A paid local helper who onboards and assists units that won't self-serve (formerly "JanAI Café operator") |
| **Escrow partner** | An RBI-authorised payment aggregator or bank that holds funds; Handel only instructs releases (REL-01, once volume justifies it) |
| **Own ledger** | Handel's double-entry record of every order's money in paise: due, paid, held, released, refunded, fees (spec §8.16) |
| **Unprotected order** | An order paid directly between the parties, recorded in the own ledger with proof and the seller's confirmation, with no escrow protection |
| **Relaxation (REL)** | One of seven allowed uses of an outside service, each behind a port with a fake and an exit plan |
