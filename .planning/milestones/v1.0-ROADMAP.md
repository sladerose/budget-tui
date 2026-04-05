# Roadmap: Household Budget Platform

## Overview

Five phases take the project from a correctly-designed data model through to a complete
household finance replacement for a manual spreadsheet. Phases 1-2 build the foundation
and data entry loop (upload a PDF, see transactions). Phases 3-4 deliver the insight layer
(categorise, budget, report). Phase 5 adds loan amortisation and payoff modelling. Each
phase delivers a coherent, independently verifiable capability before the next begins.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Foundation and Data Model** - Project scaffold, database schema, and all foundational constraints established before any feature code is written (completed 2026-04-01)
- [x] **Phase 2: PDF Ingestion and Account Management** - Working PDF upload pipeline for all household accounts; transactions land in the database correctly (completed 2026-04-04)
- [x] **Phase 3: Transaction Management and Categorisation** - Full transaction workflow including viewing, filtering, manual assignment, auto-categorisation rules, and interest/principal split (completed 2026-04-04)
- [x] **Phase 4: Budgeting and Reporting** - Spending by category, budget vs actual, income vs expenses, and net worth views that make the app a genuine spreadsheet replacement (completed 2026-04-05)
- [ ] **Phase 5: Loan Tracking and Amortisation** - Outstanding loan balances over time, amortisation schedules, payoff date projection, and extra-repayment scenarios
- [ ] **Phase 5: Loan Tracking and Amortisation** - Outstanding loan balances over time, amortisation schedules, payoff date projection, and extra-repayment scenarios

## Phase Details

### Phase 1: Foundation and Data Model
**Goal**: The project scaffold and database schema are in place with all foundational
correctness constraints established — integer-cent money storage, deduplication key design,
import audit trail, and account snapshot support — before any feature code is written.
**Depends on**: Nothing (first phase)
**Requirements**: None directly — this phase makes all v1 requirements implementable correctly.
All decisions made here cannot be retrofitted without rewriting the data model.
**Success Criteria** (what must be TRUE):
  1. The application starts, connects to the SQLite database, and the schema can be
     inspected showing all tables (accounts, transactions, categories, category_rules,
     budgets, import_batches, account_snapshots) with correct column types
  2. Running Alembic migrations from scratch on a clean database produces the full schema
     with no errors, and a second run is a no-op
  3. All monetary columns use INTEGER cents (not FLOAT or DECIMAL), the
     transactions.dedup_hash UNIQUE constraint is present, and import_batches.file_hash
     UNIQUE constraint is present — verifiable by inspecting the schema
  4. The FastAPI application responds to a health-check route, confirming the API skeleton
     is wired to the database
**Plans**: 3 plans
- [x] 01-01-PLAN.md — Project scaffold & backend infrastructure
- [x] 01-02-PLAN.md — Database foundation & core models
- [x] 01-03-PLAN.md — Migrations & API health verification

### Phase 2: PDF Ingestion and Account Management
**Goal**: Users can upload PDF bank statements for all household accounts and have
transactions extracted, deduplicated, and stored correctly — with the bank-adapter
parser pattern in place from the first parser written.
**Depends on**: Phase 1
**Requirements**: IMPT-01, IMPT-02, IMPT-03, IMPT-04, IMPT-05, ACCT-01, ACCT-02, ACCT-03, ACCT-04, ACCT-05
**Success Criteria** (what must be TRUE):
  1. User can upload a PDF statement for each of the household's actual banks and see
     the extracted transactions (date, description, amount, type) in the database
  2. Re-uploading the same PDF statement (or one with overlapping date ranges) adds zero
     duplicate transactions — the user sees an "X added, Y skipped" summary
  3. Uploading an image-only (scanned) PDF returns a clear error message rather than
     silently importing zero transactions
  4. After each import, the system confirms the opening balance plus credits minus debits
     equals the closing balance, and surfaces any discrepancy to the user
  5. User can view all accounts (transaction accounts, savings, loan accounts) in a
     unified household list with the balance updated from the most recent import
**Plans**: 4 plans
- [x] 02-01-PLAN.md — Bank adapter interface and FNB parser (completed 2026-04-03)
- [x] 02-02-PLAN.md — Backend services, repositories, and API routes (accounts + import) (completed 2026-04-03)
- [x] 02-03-PLAN.md — Account list page and Add Account dialog (React frontend) (completed 2026-04-03)
- [x] 02-04-PLAN.md — Upload Statement modal and import result display (React frontend) (completed 2026-04-04)
**UI hint**: yes

### Phase 3: Transaction Management and Categorisation
**Goal**: Users can view, filter, search, and categorise all imported transactions — with
auto-categorisation rules running on import so that most transactions arrive pre-labelled
and manual correction is the exception, not the routine.
**Depends on**: Phase 2
**Requirements**: TRAN-01, TRAN-02, TRAN-03, TRAN-04, TRAN-05, TRAN-06, TRAN-07
**Success Criteria** (what must be TRUE):
  1. User can see a paginated transaction list showing date, description, amount, account,
     and category, and can filter it by date range, account, and category, and search by
     description keyword
  2. User can change the category on any transaction individually, and the change is
     reflected immediately in all views that aggregate by category
  3. User can create a categorisation rule (e.g. "description contains NETFLIX →
     Entertainment"), and the next import automatically applies matching rules — new
     transactions arrive pre-categorised without manual intervention
  4. Loan repayment transactions display an interest component and a principal component
     separately, so the user can see how much of each repayment reduced the balance
**Plans**: 4 plans
- [x] 03-01-PLAN.md — Category rules and transaction splits backend API (completed 2026-04-04)
- [x] 03-02-PLAN.md — Frontend API client and toast infrastructure (completed 2026-04-04)
- [x] 03-03-PLAN.md — Categorisation rules management page (/rules) (completed 2026-04-04)
- [x] 03-04-PLAN.md — Transactions page enhancements (date filters, load more, loan splits) (completed 2026-04-04)
**UI hint**: yes

### Phase 4: Budgeting and Reporting
**Goal**: Users can set monthly category budgets and immediately see whether they are on
track, along with spending trends, income vs expenses, and net worth — replacing every
insight the household currently gets from a manual spreadsheet.
**Depends on**: Phase 3
**Requirements**: BUDG-01, BUDG-02, BUDG-03, REPT-01, REPT-02, REPT-03, REPT-04
**Success Criteria** (what must be TRUE):
  1. User can set a monthly spending target for each category, then view a budget vs
     actual comparison for the current month with colour-coded over/under indicators
  2. User can view a monthly income vs expenses summary (total inflows, total outflows,
     net savings) for any selected month
  3. User can view spending by category for any selected month, and spending trends for
     each category charted across multiple months
  4. User can view a net worth snapshot (total assets minus total liabilities) as of any
     month, and a chart showing net worth history over time
**Plans**: 1 plan
- [x] 04-01-PLAN.md — Budget vs actual dashboard and spending/net worth trends (completed 2026-04-05)
**UI hint**: yes

### Phase 5: Loan Tracking and Amortisation
**Goal**: Users can track outstanding loan balances over time and run payoff scenarios —
with the amortisation model anchored to the statement balance as source of truth so
locally-computed projections never silently diverge from reality.
**Depends on**: Phase 4
**Requirements**: LOAN-01, LOAN-02, LOAN-03, LOAN-04
**Success Criteria** (what must be TRUE):
  1. User can view the outstanding balance of each loan account charted over time, with
     each data point sourced from the imported statement (not locally computed)
  2. User can view a full amortisation schedule for each loan (balance, interest, and
     principal per period) projected forward from the most recent known statement balance
  3. User can see the projected payoff date for each loan based on the current balance,
     interest rate, and repayment amount — and can enter an extra monthly repayment amount
     to see how much earlier the loan would be paid off and how much total interest would
     be saved
**Plans**: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation and Data Model | 3/3 | Complete   | 2026-04-01 |
| 2. PDF Ingestion and Account Management | 4/4 | Complete   | 2026-04-04 |
| 3. Transaction Management and Categorisation | 4/4 | Complete   | 2026-04-05 |
| 4. Budgeting and Reporting | 1/1 | Complete | 2026-04-05 |
| 5. Loan Tracking and Amortisation | 0/4 | Not started | - |
