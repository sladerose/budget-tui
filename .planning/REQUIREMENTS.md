# Requirements: Household Budget Platform

**Defined:** 2026-04-01
**Core Value:** Upload our PDF statements and immediately know where our money went, whether we're on track, and what we actually own — with zero manual data entry.

## v1 Requirements

### Import

- [x] **IMPT-01**: User can upload a PDF bank statement for any supported bank
- [x] **IMPT-02**: System extracts transactions (date, description, amount, type) from uploaded PDF
- [x] **IMPT-03**: System detects and skips duplicate transactions on re-upload of the same or overlapping statement
- [x] **IMPT-04**: System verifies imported totals reconcile against statement opening/closing balance and surfaces any discrepancy to the user
- [x] **IMPT-05**: System rejects image-only (scanned) PDFs with a clear error message

### Accounts

- [x] **ACCT-01**: User can create and manage transaction accounts (cheque, savings)
- [x] **ACCT-02**: User can view current balance per account (updated on each statement import)
- [x] **ACCT-03**: User can view all accounts in a unified household view
- [x] **ACCT-04**: User can create and manage loan accounts (home loan, vehicle finance)
- [x] **ACCT-05**: Loan accounts display outstanding balance sourced from the most recent statement

### Transactions

- [x] **TRAN-01**: User can view a list of all transactions with date, description, amount, account, and category
- [x] **TRAN-02**: User can manually assign or change the category of any transaction
- [x] **TRAN-03**: User can filter transactions by date range, account, and category
- [x] **TRAN-04**: User can search transactions by description keyword
- [x] **TRAN-05**: System auto-categorises transactions on import using a rules engine (pattern/keyword matching)
- [x] **TRAN-06**: User can create, edit, and delete categorisation rules (e.g. "if description contains NETFLIX → Entertainment")
- [x] **TRAN-07**: Loan repayments are split into interest expense and principal reduction components

### Budgeting

- [x] **BUDG-01**: User can set monthly spending targets per category
- [x] **BUDG-02**: User can view budget vs actual comparison for the current month (amount spent vs target, colour-coded over/under)
- [x] **BUDG-03**: User can view income vs expenses summary for any month (total inflows, total outflows, net savings)

### Reporting

- [x] **REPT-01**: User can view spending by category for any selected month
- [x] **REPT-02**: User can view spending trends for each category across multiple months
- [x] **REPT-03**: User can view a net worth snapshot (total assets minus total liabilities) as of any month
- [x] **REPT-04**: User can view net worth over time as a chart (monthly net worth history)

### Loans

- [ ] **LOAN-01**: User can view outstanding loan balance over time for each loan account
- [ ] **LOAN-02**: System generates an amortisation schedule (balance, interest, principal per period) for each loan
- [ ] **LOAN-03**: User can view projected payoff date based on current balance, rate, and repayment amount
- [ ] **LOAN-04**: User can run extra repayment scenarios ("if we pay $X extra per month, when do we finish and how much interest do we save?")

---

## v2 Requirements

### Import Enhancements

- **IMPT-V2-01**: CSV statement import as an alternative to PDF
- **IMPT-V2-02**: OCR support for scanned/image-only bank statements

### Reporting Enhancements

- **REPT-V2-01**: Year-to-date spending summary by category
- **REPT-V2-02**: Monthly summary report (printable view: income, expenses, budget performance)
- **REPT-V2-03**: Bulk re-categorisation (apply a new rule retroactively to all historical transactions)

### Categorisation Enhancements

- **CAT-V2-01**: User can configure property/asset estimated values for net worth (with staleness indicator)
- **CAT-V2-02**: Merchant normalisation display ("WOOLWORTHS 1234 BANKSTOWN" → "Woolworths")

---

## Out of Scope

| Feature | Reason |
|---------|--------|
| Live bank API / open banking sync | OAuth per bank, legal/compliance requirements, massive scope increase — PDF import is sufficient |
| Multi-user / permissions | Single household, pooled finances — no access control needed |
| Mobile native app | PDF upload is a desktop workflow; web app is sufficient |
| ML-based auto-categorisation | Overkill for single-household scale; rules-based is more auditable and correctable |
| Investment portfolio tracking | Not mentioned in scope; add in future milestone if needed |
| Bill payment reminders | Requires notification system and scheduler; users see bills in transaction list |
| Envelope / zero-based budgeting | Requires behavioural commitment and onboarding; monthly category limits are sufficient |
| Shared expense splitting (per-person) | Finances are pooled — not needed |
| Nested / hierarchical categories | UI complexity; flat category list is sufficient |

---

## Traceability

*Updated: 2026-04-01 — roadmap created, all 28 v1 requirements mapped.*

| Requirement | Phase | Status |
|-------------|-------|--------|
| IMPT-01 | Phase 2 | Complete |
| IMPT-02 | Phase 2 | Complete |
| IMPT-03 | Phase 2 | Complete |
| IMPT-04 | Phase 2 | Complete |
| IMPT-05 | Phase 2 | Complete |
| ACCT-01 | Phase 2 | Complete |
| ACCT-02 | Phase 2 | Complete |
| ACCT-03 | Phase 2 | Complete |
| ACCT-04 | Phase 2 | Complete |
| ACCT-05 | Phase 2 | Complete |
| TRAN-01 | Phase 3 | Complete |
| TRAN-02 | Phase 3 | Complete |
| TRAN-03 | Phase 3 | Complete |
| TRAN-04 | Phase 3 | Complete |
| TRAN-05 | Phase 3 | Complete |
| TRAN-06 | Phase 3 | Complete |
| TRAN-07 | Phase 3 | Complete |
| BUDG-01 | Phase 4 | Complete |
| BUDG-02 | Phase 4 | Complete |
| BUDG-03 | Phase 4 | Complete |
| REPT-01 | Phase 4 | Complete |
| REPT-02 | Phase 4 | Complete |
| REPT-03 | Phase 4 | Complete |
| REPT-04 | Phase 4 | Complete |
| LOAN-01 | Phase 5 | Pending |
| LOAN-02 | Phase 5 | Pending |
| LOAN-03 | Phase 5 | Pending |
| LOAN-04 | Phase 5 | Pending |

**Coverage:**
- v1 requirements: 28 total
- Mapped to phases: 28 (Phase 1: 0 direct, Phase 2: 10, Phase 3: 7, Phase 4: 7, Phase 5: 4)
- Unmapped: 0

---
*Requirements defined: 2026-04-01*
*Last updated: 2026-04-01 — traceability table populated after roadmap creation*
