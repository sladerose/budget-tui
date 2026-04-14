# Household Budget Platform

## What This Is

A personal budgeting platform for a couple managing pooled household finances. It ingests PDF bank statements from multiple accounts, automatically parses and categorises transactions, and surfaces spending insights, budget tracking, and net worth over time — replacing a manual spreadsheet.

## Current Milestone: v1.2 Loan Tracking

**Goal:** Provide deep insights into debt reduction and payoff projections.

**Target features:**
- **Loan History**: Track outstanding loan balances over time from statement imports.
- **Amortisation**: Generate full amortisation schedules based on actual interest/principal splits.
- **Payoff Scenarios**: "What-if" modelling for extra repayments and interest savings.

## Core Value

Upload our PDF statements and immediately know where our money went, whether we're on track, and what we actually own — with zero manual data entry.

## Requirements

### Validated

- ✓ Parse and import transactions from PDF bank statements — v1.0
- ✓ Support transaction/savings accounts (FNB) — v1.0
- ✓ Unified household view across all accounts — v1.0
- ✓ Automate categorisation via rules engine — v1.0
- ✓ Manual categorisation and transaction search — v1.0
- ✓ Budget vs actual tracking with color coding — v1.0
- ✓ Historical cash flow and net worth reporting — v1.0
- ✓ Repayment split (interest/principal) for loan imports — v1.0
- ✓ Bulk upload multiple PDFs with auto-routing — v1.1
- ✓ Visual statement coverage grid (gap tracking) — v1.1

### Active

- [ ] Phase 07: Loan Tracking and Amortisation
- [ ] Home loan balance history chart over time
- [ ] Projected payoff scenarios with "what-if" extra repayments
- [ ] Full amortisation schedule generation

### Out of Scope

- Live bank API / open banking sync — PDF import is sufficient for now; adds significant complexity
- Multi-user access control — single household, no need for permissions
- Mobile-native app — platform TBD; start with functionality over delivery format
- Investment portfolio tracking — not mentioned; add in future milestone if needed

## Context

- The household uses a manual spreadsheet today; primary frustration is tedious monthly data entry from bank statements
- Data source: PDF bank statements from each bank (multiple banks)
- Finances are pooled — one view across both partners, no split tracking needed
- Loan features go beyond simple repayment tracking: want balance over time, interest vs principal breakdown, and "what if we pay extra?" payoff scenarios
- Platform/delivery format is not yet decided — focus on features first

## Constraints

- **Data format**: PDF bank statements only (for now) — no live API access; PDF parsing must handle varied bank formats
- **Scope**: v1 replaces the spreadsheet — don't over-engineer; get the core loop working first

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| PDF import over bank API | Simpler to start, no OAuth/bank integration complexity | ✓ Good |
| Pooled finances model | Couple treats money jointly — no split needed in v1 | ✓ Good |
| SQLite WAL mode | Enables concurrent reads/writes for FastAPI + periodic imports | ✓ Good |
| PDF word-coord extraction | More reliable than line-based text for FNB statement layout | ✓ Good |
| Rules Engine Priority | Enables deterministic multi-rule matching for overlapping keywords | ✓ Good |
| Reporting Parameterization | Endpoints accept `months` parameter for flexible history depth | ✓ Good |
| Recharts Formatter Workaround | Used `eslint-disable` for `any` due to Recharts v2 typing limits | ⚠️ Revisit v3 |
| Sequential Bulk Ingestion | Frontend-led loop provides better progress feedback and error resilience | ✓ Good |
| Period-based Gap Tracking | Identifying missing days between statements is more accurate than calendar months | ✓ Good |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd:transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd:complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
## Current State

**Milestone v1.1 Complete** — Bulk ingestion and completeness tracker implemented. Starting Milestone v1.2 (Loan Tracking).

---
*Last updated: 2026-04-05 after v1.1 completion*
