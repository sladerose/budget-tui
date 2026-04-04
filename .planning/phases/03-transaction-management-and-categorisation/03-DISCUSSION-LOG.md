# Phase 3: Transaction Management and Categorisation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions captured in CONTEXT.md — this log preserves the discussion.

**Date:** 2026-04-04
**Phase:** 03-transaction-management-and-categorisation
**Mode:** discuss
**Areas discussed:** Rules management UI, Retroactive rule application, Loan split display (TRAN-07), Pagination and date filter

---

## Areas Selected

All 4 gray areas selected by user.

---

## Decisions Made

### Rules Management UI
| Question | Answer |
|----------|--------|
| Where do rules live? | Dedicated Rules page (not a drawer or settings modal) |
| How are rules created? | Inline form at top of the rules list — pattern, category, priority, Add button |

### Retroactive Rule Application
| Question | Answer |
|----------|--------|
| What happens to existing transactions when a rule is created? | Auto-apply immediately to all uncategorised — show toast with count |

### Loan Split Display (TRAN-07)
| Question | Answer |
|----------|--------|
| How are splits created? | Manually by user — click expand/edit on repayment row, enter interest + principal |
| How are splits displayed? | Expandable sub-rows below the parent transaction row |

### Pagination and Date Filter
| Question | Answer |
|----------|--------|
| Pagination approach | Load more button — starts at 50, appends 50 on each click |
| Date filter UX | Plain `<input type="date">` fields (From / To) in existing filter bar |

---

## No corrections — all recommended options accepted
