# Phase 3: Transaction Management and Categorisation - Context

**Gathered:** 2026-04-04
**Status:** Ready for planning

<domain>
## Phase Boundary

Users can view, filter, search, and categorise all imported transactions — with auto-categorisation rules running on import so that most transactions arrive pre-labelled and manual correction is the exception, not the routine. Phase also delivers the interest/principal split display for loan repayments (TRAN-07). Budgeting, reporting, and loan amortisation are out of scope.

</domain>

<decisions>
## Implementation Decisions

### Category Rules Management UI
- **D-01:** Dedicated Rules page — a separate nav item (e.g. `/rules`). Not a drawer or modal off the Transactions page.
- **D-02:** Inline creation form at the top of the rules list — compact row with pattern field, category dropdown, priority number input, and Add button. No dialog/modal for creation.
- **D-03:** Each rule row has edit and delete actions inline in the table.

### Retroactive Rule Application
- **D-04:** Auto-apply immediately — when a rule is created, immediately call `categorize_all_uncategorized()` and show a toast notification with the count of transactions newly categorised (e.g. "12 transactions categorised"). No confirmation prompt.

### Loan Split Display and Creation (TRAN-07)
- **D-05:** Splits are created manually by the user — click an expand/edit control on a loan repayment transaction row, enter the interest amount and principal amount. No automatic detection from PDF or amortisation schedule (Phase 5 dependency avoided).
- **D-06:** Splits are displayed as expandable sub-rows below the parent repayment transaction — click a chevron/expand icon on the row to reveal indented sub-rows showing "Interest: R1,200" and "Principal: R3,800". The category picker remains on the parent row.

### Pagination
- **D-07:** Load more button — list starts at 50 transactions. A "Load more" button at the bottom appends the next 50. Uses the backend's existing `limit`/`offset` parameters. No page number controls.

### Date Range Filter
- **D-08:** Two plain `<input type="date">` fields labelled "From" and "To" added to the existing filter bar. No date picker component or calendar widget. Maps to backend's `start_date`/`end_date` query params.

### Claude's Discretion
- Exact API shape for category rules endpoints (GET list, POST create, PATCH update, DELETE)
- Whether rule priority is shown in the rules table or hidden by default
- Split entry UX details (confirm button placement, validation for splits not summing to transaction total)
- Toast notification library/component choice for retroactive categorisation feedback
- Empty state design for the Rules page when no rules exist yet

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Requirements
- `.planning/REQUIREMENTS.md` — TRAN-01 through TRAN-07 (all Phase 3 requirements)
- `.planning/ROADMAP.md` — Phase 3 goal, success criteria, and phase boundary

### Prior Phase Decisions
- `.planning/phases/01-foundation-and-data-model/01-CONTEXT.md` — Architecture (layered services/repo, integer cents, API key auth, CORS)
- `.planning/phases/02-pdf-ingestion-and-account-management/02-CONTEXT.md` — UI patterns (shadcn components, Tailwind v4, account/import UI conventions)

### Existing Models (read before planning data layer)
- `backend/app/models/transaction.py` — Transaction model (category_id nullable FK, splits relationship, dedup_hash, amount_cents)
- `backend/app/models/category.py` — Category model (name unique, soft-deleted)
- `backend/app/models/category_rule.py` — CategoryRule model (pattern, category_id FK, priority integer)
- `backend/app/models/transaction_split.py` — TransactionSplit model (transaction_id, category_id, amount_cents, memo)

### Existing Services (read before adding new logic)
- `backend/app/services/categorization_service.py` — `apply_rules_to_transaction()` and `categorize_all_uncategorized()` already implemented
- `backend/app/services/transaction_service.py` — `list()` with full filter/pagination support, `patch()` for manual categorisation
- `backend/app/api/v1/transactions.py` — GET list (all filter params), PATCH update
- `backend/app/api/v1/categories.py` — GET list, POST create

### Existing Frontend (read before adding new components)
- `frontend/src/pages/TransactionsPage.tsx` — Full transactions UI already built: search, account filter, category filter, CategoryPicker combobox, AddCategoryButton popover, Table with 5 columns
- `frontend/src/components/Shell.tsx` — Navigation shell (add Rules page nav entry here)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `TransactionsPage.tsx` — Substantial UI already exists; Phase 3 adds date inputs, load more, expandable split rows, and links to Rules page
- `CategoryPicker` (inline in TransactionsPage.tsx) — Combobox with search, reusable for category dropdowns on the Rules page
- `CategorizationService.categorize_all_uncategorized()` — Ready to call from the rule creation endpoint; just needs an API surface
- `TransactionService.list()` — Already accepts `start_date`, `end_date`, `limit`, `offset` — frontend just hasn't wired them up yet
- `TransactionSplit` model — Fully defined; needs service + API endpoints for create/update/delete

### Established Patterns
- shadcn component set: Table, Card, Badge, Button, Input, Select, Popover+Command (combobox), Dialog — use these consistently
- TanStack Query: `useQuery` for data, `useMutation` + `queryClient.invalidateQueries` for writes
- Integer cents throughout — `formatZAR(amount_cents)` in `frontend/src/lib/utils.ts`
- Layered backend: API router → Service → Repository → SQLAlchemy model

### Integration Points
- `frontend/src/components/Shell.tsx` — Add "Rules" nav item
- `frontend/src/pages/TransactionsPage.tsx` — Add date range inputs to filter bar, add load more button, add expandable split rows
- `frontend/src/api/transactions.ts` — Wire up `start_date`, `end_date`, `limit`, `offset` params
- `backend/app/api/v1/` — New `category_rules.py` router (CRUD for CategoryRule)
- `backend/app/api/v1/transactions.py` — New `/splits` sub-resource or endpoint for TransactionSplit CRUD
- `backend/app/main.py` — Register new routers

</code_context>

<specifics>
## Specific Ideas

- The `CategoryPicker` combobox component in TransactionsPage.tsx uses Popover+Command — the same pattern should be used for the category dropdown in the Rules page inline form.
- The `categorize_all_uncategorized()` call should happen server-side when the category rule is created (i.e. in the POST `/api/v1/category-rules` handler), not as a separate client-triggered action.
- For split entry, validate that interest + principal = transaction amount_cents before saving. Show a validation error if they don't sum correctly.
- The TransactionSplit.memo field can hold labels like "Interest" and "Principal" — use these as display labels in the expandable sub-rows.

</specifics>

<deferred>
## Deferred Ideas

- Bulk re-categorisation (apply a rule retroactively to ALL transactions, not just uncategorised ones) — v2 requirement (REPT-V2-03), out of scope for Phase 3
- Merchant normalisation ("WOOLWORTHS 1234 BANKSTOWN" → "Woolworths") — v2 (CAT-V2-02)
- Editing/deleting categories — not in Phase 3 requirements; only create is needed
- Automatic split detection from PDF or amortisation schedule — Phase 5 dependency; Phase 3 uses manual entry only

</deferred>

---

*Phase: 03-transaction-management-and-categorisation*
*Context gathered: 2026-04-04*
