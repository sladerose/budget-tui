# Project Research Summary

**Project:** Household Budget Platform
**Domain:** Personal finance — PDF bank statement ingestion, categorisation, budgeting, loan tracking
**Researched:** 2026-04-01
**Confidence:** MEDIUM-HIGH

---

## Executive Summary

This is a single-household personal finance platform built around a core PDF ingestion loop: upload a bank statement, extract transactions, categorise them, and report on where the money went. The research is unambiguous on the fundamental approach — Python on the backend (no other language has a credible PDF table extraction ecosystem), FastAPI as the API layer, SQLite as the datastore for v1 (no multi-user concurrency, zero infrastructure), and a React + Vite + TypeScript SPA on the frontend. The architecture should be layered: each bank gets its own isolated parser implementing a shared interface, business logic lives in a pure domain layer, and the API layer does nothing except orchestrate, validate, and shape responses.

The most important technical decisions are front-loaded. The parser-per-bank pattern, deduplication key design, integer-cents money storage, and import audit trail are all foundational choices that cannot be retrofitted without rewriting the data model or all existing parsers. Three of the five critical pitfalls are things that will seem fine at first and break silently — wrong transaction counts, slightly wrong monetary totals, loan balances that slowly drift from bank reality. The prevention strategies are clear and well-understood; they just need to be baked into the first implementation, not added later.

The feature scope is well-bounded. An MVP that replaces a household spreadsheet is eight features: PDF import, transaction list, duplicate detection, spending by category, budget vs actual, income vs expenses, multi-account view, and net worth snapshot. Loan amortisation, trend charts, rules-based auto-categorisation, and the monthly report are high-value follow-on features but have no blockers beyond the MVP being complete. Anti-features are explicitly called out — no live bank API integration, no ML categorisation, no multi-user auth, no mobile native app.

---

## Key Findings

### Recommended Stack

Python is the non-negotiable backend language because bank statement ingestion depends on PDF table extraction, and the Python ecosystem (pdfplumber as primary, pypdf as fallback) has no viable equivalent in Node.js or Go. FastAPI is the right framework: async, Pydantic validation built in, lean API surface, and no Django-style overhead that would be wasted on a single-user app. SQLite is the right database for v1 — zero infrastructure, trivially backed up as a single file, and SQLAlchemy's abstraction layer keeps Postgres upgrade path open. On the frontend, React + Vite + TypeScript is the standard SPA stack; TanStack Query handles server state; Recharts covers all required chart types natively in React. Do not use Next.js for v1 — SSR adds deployment and hydration complexity with no visible benefit for a household app accessed from one location.

**Core technologies:**
- Python 3.12+: Runtime — only language with credible PDF table extraction ecosystem
- FastAPI 0.111+: API framework — async, Pydantic native, lean surface area for single-user scope
- SQLAlchemy 2.0+ / Alembic 1.13+: ORM and migrations — abstracts storage; Postgres upgrade is one config line
- SQLite 3.45+: Datastore — zero infrastructure, single-file backup, sufficient for single-household concurrency
- pdfplumber 0.11.x: Primary PDF parser — coordinate-aware table extraction, pure Python, no system dependencies
- pypdf 4.x: Secondary PDF parser — lightweight fallback for simple line-per-transaction statement formats
- Python decimal.Decimal: Financial arithmetic — IEEE 754 float is explicitly prohibited for money
- React 18.x + TypeScript 5.x + Vite 5.x: Frontend SPA stack — industry standard, excellent TypeScript support
- TanStack Query 5.x: Server state management — handles caching, loading states, background refetch for all API data
- Recharts 2.x: Charts — React-native, responsive, covers bar/line/pie for all required views
- Tailwind CSS 3.x: Styling — utility-first, no custom CSS overhead

**Do not use:** camelot-py (Ghostscript system dep), tabula-py (Java JVM dep), pdfminer.six directly (pdfplumber wraps it), Next.js (SSR overhead), PostgreSQL for v1 (infrastructure overhead with no benefit).

### Expected Features

The feature research draws on Mint, YNAB, Actual Budget, Monarch Money, PocketSmith, Copilot, and MoneyDance to establish domain norms with MEDIUM-HIGH confidence on table stakes.

**Must have — P0 (replaces the spreadsheet):**
- PDF import with transaction extraction (multiple bank formats) — core data entry loop; nothing works without it
- Transaction list with manual category assignment — foundational view; fallback when automation fails
- Duplicate detection on import — statement overlap is common; without this, all totals are wrong
- Spending by category (monthly) — the primary "where did the money go?" answer
- Budget vs actual comparison (monthly) — defines whether the household is on track
- Income vs expenses summary — monthly P&L; did we spend more than we earned?
- Multi-account view with balances — users have multiple accounts; unified view is expected
- Net worth snapshot — assets minus liabilities; the household's financial position at a point in time

**Should have — P1 (high value, first follow-on phase):**
- Rules-based auto-categorisation (seed rules + user-managed rules) — eliminates most manual work; must be pattern/fuzzy match, not exact string
- Net worth over time (trend chart) — shows financial trajectory, not just a snapshot
- Loan amortisation schedule + payoff calculator — core for mortgage/vehicle finance households
- Spending trends by category (multi-month) — reveals habit drift
- Monthly summary report — replaces the spreadsheet report page

**Defer to v2+:**
- Category budget rollover, bulk re-categorisation, year-to-date reports, CSV import, investment tracking

**Anti-features — explicitly do not build:**
- Live bank API / open banking, ML categorisation, multi-user auth, mobile native app, envelope budgeting, receipt capture, savings goals automation, nested categories

### Architecture Approach

The recommended architecture is five strict layers with dependencies flowing downward only: Ingestion (PDF pipeline), Persistence (SQLAlchemy + SQLite repositories), Domain (pure business logic — no I/O), Application (FastAPI routes — orchestration, validation, response shaping), and Presentation (React SPA). The most architecturally critical decision is the parser-per-institution pattern at Layer 1: each bank gets a named parser module implementing a shared `BaseParser` interface with a `parse(pdf_path) -> list[Transaction]` contract. Business logic (categorisation engine, budget calculator, loan amortisation, net worth aggregator) lives exclusively in the Domain layer as pure functions — never inline in API routes. The `import_batches` table is mandatory from day one to provide an audit trail linking every transaction to its source file and parser version.

**Major components:**
1. Ingestion layer — FileReceiver, InstitutionRouter, ParserRegistry, per-bank parsers, TransactionNormaliser, DeduplicationService, ImportBatchWriter
2. Persistence layer — SQLAlchemy models, repository modules, Alembic migrations (accounts, transactions, categories, category_rules, budgets, import_batches, account_snapshots)
3. Domain layer — CategorisingEngine, BudgetCalculator, NetWorthAggregator, LoanAmortisationService, SpendingAnalyser (all pure functions, no I/O)
4. Application layer — FastAPI route handlers, input validation (Pydantic schemas), ImportOrchestrator, ReportingService
5. Presentation layer — React pages (Dashboard, Accounts, Transactions, Budgets, Reports, Import), TanStack Query hooks, Recharts components

**Build order (dependency-driven):** Project scaffold → database setup + schema → repository layer → PDF ingestion pipeline + domain layer (parallel) → API routes → reporting routes → UI. Auth middleware is minimal for a single-user app and can be added alongside the first API routes.

**Key schema decisions already made by research:**
- Monetary amounts stored as `NUMERIC(14,2)` in SQLite (or INTEGER cents — research recommends INTEGER cents to avoid NUMERIC rounding at the DB level)
- `transactions.dedup_hash` with `UNIQUE (account_id, dedup_hash)` constraint enforces deduplication at DB level
- `import_batches.file_hash` with `UNIQUE (account_id, file_hash)` prevents re-importing the same PDF
- `account_snapshots` table captures balance-per-import as ground truth for loan tracking
- Transaction date stored as `DATE` type with no timezone conversion — statement date is financial date of record

### Critical Pitfalls

1. **Assuming a single PDF structure across banks** — Build the bank-adapter (parser-per-institution) pattern before writing any parser code. After every import, verify: `opening_balance + credits - debits == closing_balance` and surface any discrepancy as a hard error. Phase: ingestion (day one).

2. **Transaction deduplication failure on overlapping imports** — Deduplication key must be `hash(account_id + date + amount + normalised_description)` — not just `date + amount`. Enforce at both application and database levels (`UNIQUE` constraint). Show the user a "X added, Y skipped" diff after every import. Phase: ingestion schema, before first data is stored.

3. **Floating-point arithmetic in monetary calculations** — Store all money as INTEGER cents in the database. Use Python `decimal.Decimal` with `ROUND_HALF_UP` for all calculations. This is not optional for a finance application. Phase: data model, before any financial calculations are written.

4. **Loan amortisation model mismatch** — Bank-computed interest and locally-computed interest will diverge due to day-count conventions and compounding frequency differences. The statement balance is always the source of truth. Treat the locally-computed amortisation schedule as a projection from the most recent known anchor balance, not as a definitive calculation. Phase: loan feature phase.

5. **Category drift from merchant name changes** — Exact-string match rules silently fail when a bank changes how a merchant name appears (e.g., `WOOLWORTHS 1234` becomes `WOOLWORTHS SUPERMARKETS AU`). Use pattern/substring/regex matching from the first rule written. Implement a merchant normalisation layer to strip noise tokens. Phase: categorisation engine (initial design).

---

## Implications for Roadmap

Based on the combined research, the feature dependency chain and pitfall phase mapping point to a clear phase structure. The ingestion pipeline is the critical path dependency: nothing else is testable or demonstrable until transactions can be imported.

### Phase 1: Foundation and Data Model
**Rationale:** Schema decisions (integer cents, dedup hash, import_batches, account_snapshots, DATE type for transactions) cannot be retrofitted. Establishing these correctly before any feature code is written avoids the three most destructive pitfalls (P2, P3, P6 from PITFALLS.md).
**Delivers:** Project scaffold, SQLite database, full schema with all tables and indexes, Alembic migration tooling, repository layer with typed query functions, FastAPI skeleton with no routes yet.
**Addresses:** Foundational requirements from ARCHITECTURE.md build steps 1-5.
**Avoids:** Floating-point money storage (P3), missing dedup constraint (P2), missing import audit trail (P6 from architecture anti-patterns).
**Research flag:** Standard patterns — no deeper research needed. SQLAlchemy + Alembic + SQLite setup is well-documented.

### Phase 2: PDF Ingestion Pipeline
**Rationale:** The entire feature set depends on transactions existing in the database. The ingestion pipeline is the hardest technical problem in the project and must be solved first, before any UI or reporting work begins. The bank-adapter pattern must be established here — retrofitting it is a full rewrite.
**Delivers:** Working PDF upload endpoint, InstitutionRouter, ParserRegistry, first 1-2 bank parsers (the ones the household actually uses), TransactionNormaliser, DeduplicationService with application + DB-level enforcement, ImportBatchWriter, reconciliation check (opening + debits - credits == closing), scanned-PDF guard (zero-character detection).
**Addresses:** P0 feature — "PDF import with transaction extraction." PITFALLS P1 (bank adapter), P2 (deduplication), P8 (reconciliation gate), P9 (image PDF guard).
**Avoids:** Generic single-parser approach (Architecture Anti-Pattern 1), silent import failures.
**Research flag:** Needs phase research. Per-institution parser implementation requires inspecting actual bank PDFs from the specific banks in use. pdfplumber strategy settings (text vs stream mode) need tuning per institution.

### Phase 3: Transaction Management and Manual Categorisation
**Rationale:** Once transactions are in the database, the user needs to view and manage them. Manual categorisation is the fallback that must work before auto-categorisation is added.
**Delivers:** Transaction list API (filtered by account, date range, category), manual category assignment endpoint, category CRUD (create/edit/delete with seed categories), account management UI, transaction list page with filtering and category selector.
**Addresses:** P0 features — transaction list, manual categorisation, multi-account view with balances.
**Avoids:** Categorising at query time (Architecture Anti-Pattern 3) — category_id is stored on the transaction row at import/assignment time.
**Research flag:** Standard patterns — CRUD API + list UI is well-understood.

### Phase 4: Budgeting and Core Reports
**Rationale:** With categorised transactions, the three core reports become possible: spending by category, budget vs actual, and income vs expenses. This is the phase that makes the app genuinely replace a spreadsheet.
**Delivers:** Budget creation/management (per-category monthly limits), spending by category report (monthly), budget vs actual comparison, income vs expenses summary, net worth snapshot, dashboard page assembling all core views.
**Addresses:** P0 features — spending by category, budget vs actual, income vs expenses, net worth snapshot.
**Implements:** BudgetCalculator, NetWorthAggregator, SpendingAnalyser domain components.
**Research flag:** Standard patterns — budget comparison and aggregation logic is well-documented.

### Phase 5: Auto-Categorisation Rules Engine
**Rationale:** Manual categorisation at scale becomes a maintenance burden. The rules engine is the primary quality-of-life improvement after the MVP is working. Must be built as pattern/fuzzy matching from the start — retrofitting exact-match rules breaks on merchant name drift (PITFALLS P5).
**Delivers:** Category rules table and CRUD API, CategorisingEngine (substring/regex matching, priority ordering), automatic categorisation on import, POST /api/categories/test-rule preview endpoint, rule management UI, bulk re-categorisation trigger.
**Addresses:** P1 feature — rules-based auto-categorisation. PITFALLS P5 (category drift).
**Avoids:** Client-side rule evaluation (Architecture Anti-Pattern 5), exact-match rules.
**Research flag:** Standard patterns — rule engine design is well-understood for this scale.

### Phase 6: Loan Tracking and Amortisation
**Rationale:** Home loan and vehicle finance are explicitly in scope. Depends only on account support (complete after Phase 3) and account_snapshots (in schema from Phase 1). This phase involves the most domain complexity — the loan amortisation model mismatch pitfall (PITFALLS P4) and the repayment-as-expense pitfall (PITFALLS P7) must both be addressed in the design before any code is written.
**Delivers:** Loan account type with user-configured rate/term fields, account_snapshots populated from each import, LoanAmortisationService (anchor-point model, forward projection from most recent known balance), amortisation schedule view, payoff date, payoff scenario calculator (extra repayment input), interest vs principal breakdown, balance over time chart.
**Addresses:** P1 features — loan amortisation schedule, payoff calculator. P0 feature — loan/liability account support.
**Avoids:** PITFALLS P4 (self-computed balance diverging from statement), P7 (full repayment treated as expense).
**Research flag:** May need phase research. Day-count convention (30/360 vs 30/365) and compounding frequency differ by bank and loan product. Research the specific conventions used by the banks in scope.

### Phase 7: Trend Charts and Monthly Report
**Rationale:** Completes the P1 feature set. Spending trends and the monthly summary report are the last pieces that make the app a genuine replacement for the household spreadsheet. Net worth over time is a motivating view that requires multiple months of data to be meaningful — Phase 7 is the right time to build it.
**Delivers:** Net worth over time chart (monthly snapshots), spending trend by category (multi-month line/bar chart), monthly summary report (income, expenses by category, net savings, budget performance), year-to-date view.
**Addresses:** P1 features — net worth over time, spending trends, monthly summary report.
**Research flag:** Standard patterns — charting with Recharts is well-documented.

### Phase Ordering Rationale

- Phases 1-2 are non-negotiable first: schema decisions and ingestion pipeline are the foundation everything else depends on. There is no shortcut.
- Phase 3 before Phase 4: you cannot build meaningful reports without categorised transactions in the database.
- Phase 4 before Phase 5: the manual categorisation workflow must work and be understood before adding automation on top of it.
- Phase 5 before Phase 6: loan transactions imported in Phase 6 benefit from having a working rules engine available for categorisation.
- Phase 6 before Phase 7: net worth over time requires loan balances to be modelled correctly; building Phase 7 first would mean rebuilding the net worth chart when loans are added.

### Research Flags

Phases requiring deeper research during planning:
- **Phase 2 (PDF Ingestion):** Per-institution parser implementation requires inspecting actual PDFs from the specific banks in use. pdfplumber page-crop regions and table-extraction strategy settings vary by bank. Cannot be designed without real statements.
- **Phase 6 (Loan Tracking):** The specific day-count convention and compounding frequency used by the banks in scope determines whether the amortisation model is accurate. Research the actual product terms for home loan and vehicle finance accounts in use.

Phases with standard, well-documented patterns (phase research optional):
- **Phase 1 (Foundation):** SQLAlchemy + Alembic + SQLite setup is thoroughly documented.
- **Phase 3 (Transaction Management):** REST CRUD + list UI is well-understood.
- **Phase 4 (Budgeting and Reports):** Aggregation queries and budget comparison logic are standard.
- **Phase 5 (Rules Engine):** Rules table + pattern matching at this scale is well-documented.
- **Phase 7 (Trend Charts):** Recharts integration patterns are thoroughly documented.

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | Core technology choices (Python, FastAPI, SQLite, React, pdfplumber) are based on clear architectural reasoning independent of specific versions. Specific library versions need verification against PyPI/npm before use — web access was unavailable at research time. |
| Features | MEDIUM-HIGH | Table stakes derived from multiple well-known tools (YNAB, Actual Budget, Monarch Money, Mint, PocketSmith). Differentiator prioritisation (P1 features) is MEDIUM — based on training knowledge, not live user research. |
| Architecture | MEDIUM | Layer structure and component patterns are well-established for this type of app. Institution-specific parser behaviour is based on general PDF structure knowledge — cannot be verified without real PDFs from target banks. |
| Pitfalls | HIGH | Core pitfalls (floating-point money, deduplication failure, parser-per-bank, loan balance drift) are well-established engineering failures in this domain. Prevention strategies are deterministic and known. |

**Overall confidence:** MEDIUM-HIGH

### Gaps to Address

- **Specific bank PDF formats:** The per-institution parsers (Phase 2) cannot be designed in detail without inspecting real bank statements from the specific institutions in use. This is the largest unknown. Gather real statements before Phase 2 planning.
- **Library version verification:** All specific version numbers in STACK.md were produced without web access. Verify pdfplumber, pypdf, fastapi, sqlalchemy, pydantic, react, @tanstack/react-query, and recharts versions against PyPI and npm before beginning implementation.
- **Loan product terms:** The day-count convention and compounding frequency for the specific home loan and vehicle finance products in use determine the accuracy of the amortisation model. Verify against loan product documents before Phase 6 planning.
- **ARCHITECTURE.md stack mismatch:** The ARCHITECTURE.md file references Next.js, Drizzle ORM, and PostgreSQL in several places — these conflict with the STACK.md recommendations (FastAPI, SQLAlchemy, SQLite). The STACK.md reasoning is stronger and should take precedence. The architectural layer structure, component boundaries, data flows, and schema designs from ARCHITECTURE.md are all valid and portable to the FastAPI + SQLAlchemy + SQLite stack; only the specific technology names differ.

---

## Sources

### Primary (HIGH confidence)
- STACK.md — technology selection with architectural rationale
- PITFALLS.md — domain pitfalls from personal finance engineering and PDF parsing practice
- Python decimal module documentation — financial arithmetic requirements
- Standard loan amortisation mathematics (constant-payment mortgage formula)

### Secondary (MEDIUM confidence)
- FEATURES.md — feature landscape derived from Mint, YNAB, Actual Budget, Monarch Money, PocketSmith, Copilot, MoneyDance (training knowledge, cutoff August 2025)
- ARCHITECTURE.md — layered architecture patterns for web applications with ingestion pipelines

### Tertiary (LOW confidence — verify before use)
- Specific library versions in STACK.md: pdfplumber 0.11.x, pypdf 4.x, fastapi 0.111+, sqlalchemy 2.0+, pydantic 2.x, react 18.x, @tanstack/react-query 5.x, recharts 2.x — all need verification against PyPI/npm (web access was unavailable at research time)

---

*Research completed: 2026-04-01*
*Ready for roadmap: yes*
