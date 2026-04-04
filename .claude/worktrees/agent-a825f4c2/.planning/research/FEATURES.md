# Feature Landscape

**Domain:** Household budgeting platform — PDF statement import, couple with pooled finances
**Researched:** 2026-04-01
**Confidence note:** Analysis draws on training knowledge of Mint, YNAB, PocketSmith, Monarch Money, Actual Budget, MoneyDance, and Copilot. Confidence is MEDIUM-HIGH for table stakes (well-established domain norms) and MEDIUM for differentiators.

---

## Table Stakes

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| Transaction list (date, description, amount) | Foundational data view — every budgeting tool has it | Low | Must support filtering by date range, account, category |
| Manual transaction categorisation | Users will always need to correct or override automation | Low | Categories must be editable; the fallback when automation fails |
| Category-level spending summary (monthly) | The core "where did my money go?" view | Low-Med | Group by category, show totals |
| Budget creation (monthly spend targets per category) | Defines "on track" — without this you have accounting, not budgeting | Med | Per-category limits; easy to set and update |
| Budget vs actual comparison | Immediate answer to "did we overspend?" | Med | Target vs spent per category; colour-coded over/under |
| Income vs expense summary | Month-level P&L — did we spend more than we earned? | Low | Inflows vs outflows; net savings for the period |
| Multi-account support | Users have multiple accounts — unified view is the norm | Med | All accounts, balances, transaction history |
| Account balance display | Users want to see current balance per account | Low | Balance at import date; updated with each statement upload |
| Transaction import (PDF upload) | The primary data entry mechanism | High | The core loop — without it nothing works |
| Duplicate detection on import | Re-uploading a statement must not create duplicates | Med | Hash or date+amount+description matching; critical for statement-by-statement imports |
| Date range filtering / month navigation | Users think in months | Low | Standard month picker; YTD view |
| Loan/liability account support | Home loans and vehicle finance are core requirements | Med | Distinct from transaction accounts; balance = outstanding debt |
| Net worth snapshot | Assets minus liabilities — captures financial position | Med | Sum of all account balances |

---

## Differentiators

### Categorisation Recommendation: Rules-Based, Not ML

ML categorisation requires training data at scale and model infrastructure. For a single-household tool it will produce poor results and is over-engineered. Rules-based (keyword/merchant matching) is deterministic, auditable, and improvable. Ship with a seed ruleset, let users add/edit/delete rules. YNAB and Actual Budget both use this model.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| Auto-categorisation via rules engine | Eliminates most manual work | Med | Seed ruleset + user-managed rules; match on description substring or regex |
| User-managed categorisation rules | Correcting once fixes it forever | Low-Med | "Always categorise NETFLIX as Entertainment" |
| Bulk re-categorisation | Fix a whole month in one action | Med | Useful when a new rule is added retroactively |
| Merchant normalisation | "WOOLWORTHS 1234 BANKSTOWN" → "Woolworths" | Med | Makes list readable; enables reliable rule matching |
| Net worth over time (trend chart) | Shows financial trajectory, not just a snapshot | Med | Chart of net worth per month |
| Home loan amortisation schedule | Shows how balance, interest, and principal change over time | Med-High | Inputs: balance, rate, repayment; output: schedule table |
| Loan payoff calculator (extra repayment scenarios) | Answers the most common loan question | Med | Extra repayment input → new payoff date + interest saved |
| Interest vs principal breakdown per loan | Shows true cost of debt | Med | Parsed from statement or computed from amortisation model |
| Spending trend charts (category over time) | "Is our grocery spend creeping up?" | Med | Line/bar chart per category across months |
| Monthly summary report | Replaces the spreadsheet report | Med | Income, expenses by category, net savings, budget performance |
| Running balance per account | See balance at each transaction point | Low-Med | Useful for reconciliation |
| Search / filter transactions | "What did we spend at X?" | Low | Full-text search on description; filter by category, date, amount |
| Custom categories | Households have idiosyncratic categories | Low | User-defined beyond seed set |

### Loan/Mortgage Tracking Detail

**What users need (MEDIUM confidence):**
1. Outstanding balance (from statement)
2. Monthly repayment amount
3. Interest vs principal split (extracted from statement or derived)
4. Balance over time graph
5. Payoff date (calculated from current balance, rate, repayment)
6. Extra repayment scenario: "if we pay $X extra per month, when do we finish?"
7. Total interest remaining

**Implementation recommendation:** Extract balance and repayment from PDF where possible. Store interest rate and loan term as user-configured fields (parsing them from PDFs is unreliable). Compute amortisation schedule in the application. Vehicle finance uses the same model as home loans.

**Dependency chain:** Amortisation schedule → Payoff calculator → Interest/principal breakdown. Build in that order.

---

## Reporting Features (Priority Order)

| Report | Value | Complexity | Priority |
|--------|-------|------------|----------|
| Monthly spend by category | Core — "where did the money go?" | Low | P0 |
| Budget vs actual (monthly) | Core — "did we overspend?" | Low-Med | P0 |
| Income vs expenses (monthly) | Core — "did we save anything?" | Low | P0 |
| Net worth over time | High — motivating, tracks financial health | Med | P1 |
| Spending trend by category (multi-month) | High — reveals drift and habits | Med | P1 |
| Loan amortisation schedule view | High for loan-heavy households | Med-High | P1 |
| Payoff scenario comparison | Actionable insight for loans | Med | P1 |
| Monthly summary (printable view) | Replaces the spreadsheet report | Med | P1 |
| Year-to-date spending by category | Annual review / tax use case | Low-Med | P2 |

---

## Anti-Features

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| Live bank API / open banking | OAuth per bank, legal/compliance, bank approval — massive scope increase | PDF import is already scoped and sufficient |
| ML-based auto-categorisation | Requires training infrastructure; degrades on small datasets; black-box corrections frustrate users | Rules-based engine is better at this scale |
| Multi-user accounts / permissions | Pooled finances, one household — no split needed | Single-user model |
| Mobile native app | Doubles frontend surface; PDF upload is a desktop workflow | Web app with responsive layout is sufficient |
| Investment portfolio tracking | Out of scope; requires broker data, valuations, dividends | Separate milestone if needed |
| Envelope/zero-based budgeting model | YNAB's model is powerful but requires behavioural commitment and onboarding overhead | Simple category budget with monthly limits |
| Bill payment reminders | Adds notification system, scheduler, ongoing ops | Users see bills in the transaction list |
| Shared expense splitting (per-person) | Finances are pooled — not needed | Single household view |
| Receipt/photo capture | Adds storage and OCR pipeline; bank statements already capture transactions | Redundant given PDF source |
| CSV import (v1) | Adds second import format immediately; increases parsing surface | Add after PDF is working, if requested |
| Nested / hierarchical categories | UI complexity, rarely used well in practice | Flat category list with user-defined names |
| Savings goals with automatic tracking | Separate data model and UI surface | Net worth trend and account balances serve this implicitly |

---

## Feature Dependencies

```
PDF import (parser) → Transaction list
Transaction list → Manual categorisation
Transaction list → Duplicate detection
Transaction list + Categorisation → Spending by category
Spending by category → Budget vs actual
Spending by category → Spending trends (multi-month)

Account support → Multi-account view
Multi-account view → Net worth snapshot
Net worth snapshot → Net worth over time

Loan account support → Outstanding balance view
Outstanding balance + user-configured rate → Amortisation schedule
Amortisation schedule → Payoff date
Amortisation schedule → Interest vs principal breakdown
Amortisation schedule + extra-payment input → Payoff calculator

Rules engine → Auto-categorisation on import
Manual categorisation correction → Rule-creation workflow (optional shortcut)
```

**Critical path for MVP:** PDF import → Transaction list → Categorisation → Spending by category → Budget vs actual

Loan features can follow in a subsequent phase — they depend only on account support, not on categorisation.

---

## MVP Recommendation

**P0 — must ship (replaces the spreadsheet):**
1. PDF import with transaction extraction (multiple bank formats)
2. Transaction list with manual category assignment
3. Duplicate detection
4. Spending by category (monthly)
5. Budget vs actual (monthly)
6. Income vs expenses summary
7. Multi-account view with balances
8. Net worth snapshot

**P1 — high value, ship early in next phase:**
9. Rules-based auto-categorisation (seed rules + user rules)
10. Net worth over time chart
11. Loan amortisation schedule + payoff calculator
12. Spending trends (category over time, multi-month)
13. Monthly summary report

**P2 / future milestones:**
- Category budget rollover
- Bulk re-categorisation
- Year-to-date reports
- CSV import
- Investment tracking

---

## Sources

- Domain knowledge: Mint (retired 2024), YNAB, Actual Budget, Monarch Money, PocketSmith, Copilot, MoneyDance — feature sets from training data (knowledge cutoff August 2025). Confidence: MEDIUM-HIGH for table stakes, MEDIUM for differentiators.
- WebSearch unavailable at research time — no live source verification.
- Loan amortisation mathematics are standard (constant-payment mortgage formula) — HIGH confidence on the computational model.
