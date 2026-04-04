# Household Budget Platform

## What This Is

A personal budgeting platform for a couple managing pooled household finances. It ingests PDF bank statements from multiple accounts, automatically parses and categorises transactions, and surfaces spending insights, budget tracking, and net worth over time — replacing a manual spreadsheet.

## Core Value

Upload our PDF statements and immediately know where our money went, whether we're on track, and what we actually own — with zero manual data entry.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Parse and import transactions from PDF bank statements (multiple banks)
- [ ] Support cheque/transaction accounts, savings accounts, home loans, and vehicle finance
- [ ] Automatically categorise transactions (food, fuel, entertainment, etc.)
- [ ] Display spending by category with monthly breakdown
- [ ] Budget vs actual tracking — did we overspend this month?
- [ ] Net worth view — total assets minus liabilities over time
- [ ] Home loan tracking: outstanding balance, interest/principal split, payoff scenarios
- [ ] Vehicle finance tracking: outstanding balance, interest/principal split, payoff scenarios
- [ ] Monthly summary report: income, expenses, budget performance
- [ ] Unified household view across all accounts (pooled couple finances)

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
| PDF import over bank API | Simpler to start, no OAuth/bank integration complexity, user already does this manually | — Pending |
| Pooled finances model | Couple treats money jointly — no split/attribution needed in v1 | — Pending |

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

Phase 01 complete — FastAPI + Vite scaffold, all 7 SQLAlchemy models, Alembic migrations at head, SQLite WAL mode, and health check verified against live DB.

---
*Last updated: 2026-04-01 — Phase 01: Foundation and Data Model complete*
