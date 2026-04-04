# Phase 3: Transaction Management and Categorisation — Research

**Researched:** 2026-04-04
**Domain:** Transaction UI, category rules engine, split display, FastAPI CRUD endpoints
**Confidence:** HIGH — all findings verified directly from the codebase (prior phases) and confirmed patterns

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** Dedicated Rules page at `/rules` — separate nav item, not a drawer or modal.
- **D-02:** Inline creation form at the top of the rules list — compact row with pattern, category dropdown, priority number input, and Add button. No dialog/modal for creation.
- **D-03:** Each rule row has edit and delete actions inline in the table.
- **D-04:** Auto-apply immediately — when a rule is created, call `categorize_all_uncategorized()` server-side in the POST handler and return the count so the frontend can show a toast (e.g. "12 transactions categorised").
- **D-05:** Loan splits are created manually by the user — no automatic detection.
- **D-06:** Splits displayed as expandable sub-rows below the parent row; chevron expand control; category picker stays on parent row.
- **D-07:** Load more button — start at 50, append next 50. No page controls. Uses `limit`/`offset`.
- **D-08:** Two plain `<input type="date">` fields ("From" / "To") in the filter bar. Maps to `start_date`/`end_date` query params.

### Claude's Discretion

- Exact API shape for category rules endpoints (GET list, POST create, PATCH update, DELETE)
- Whether rule priority is shown in the rules table or hidden by default
- Split entry UX details (confirm button placement, validation for splits not summing to transaction total)
- Toast notification library/component choice for retroactive categorisation feedback
- Empty state design for the Rules page when no rules exist yet

### Deferred Ideas (OUT OF SCOPE)

- Bulk re-categorisation of all transactions (REPT-V2-03)
- Merchant normalisation (CAT-V2-02)
- Editing/deleting categories
- Automatic split detection from PDF or amortisation schedule
</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| TRAN-01 | User can view a list of all transactions with date, description, amount, account, and category | TransactionsPage already renders these columns; Phase 3 adds date range filter and load-more pagination |
| TRAN-02 | User can manually assign or change the category of any transaction | `CategoryPicker` combobox and `PATCH /api/v1/transactions/{id}` already exist and work; Phase 3 wires date/load-more state around them |
| TRAN-03 | User can filter transactions by date range, account, and category | Account + category filters exist; date range `<input type="date">` fields need to be added to the filter bar and wired to the existing `start_date`/`end_date` backend params |
| TRAN-04 | User can search transactions by description keyword | Search input exists; `TransactionService.list()` already filters on `description` and `original_description` ilike |
| TRAN-05 | System auto-categorises transactions on import using a rules engine | `CategorizationService.apply_rules_to_transaction()` is already called in `import_service.py` (verify); Phase 3 ensures rules are applied on every new import batch |
| TRAN-06 | User can create, edit, and delete categorisation rules | New `category_rules.py` router + `CategoryRuleService` needed; UI is the new `/rules` page |
| TRAN-07 | Loan repayments split into interest and principal components | `TransactionSplit` model fully defined; needs service + API + expandable sub-row UI |
</phase_requirements>

---

## Summary

Phase 3 is primarily a **wiring and surface-area phase**, not a deep engineering phase. The data models, filtering service, categorisation service, and transaction patch endpoint were all built in Phases 1 and 2. What is missing is: (a) a CRUD API for `CategoryRule`, (b) a service + API for `TransactionSplit`, (c) frontend wiring of the date range and load-more controls that the backend already supports, and (d) the expandable split-row UI and the new `/rules` page.

The highest-risk task is the expandable split row on the Transactions page because it requires state management per row, a new API resource, and a validation rule (interest + principal must equal transaction total). The rest of the work is straightforward: creating a standard CRUD router following the exact pattern used in `categories.py` and `accounts.py`, and adding a new page to the React router.

The categorisation auto-apply on rule creation (D-04) is a single server-side call: `CategorizationService.categorize_all_uncategorized()` at the end of the POST handler, returning the count in the response body so the frontend can display a toast.

**Primary recommendation:** Build in two streams — backend new endpoints first (category rules CRUD, transaction splits CRUD), then frontend (rules page, transactions page enhancements) — with each stream independently testable.

---

## Project Constraints (from CLAUDE.md)

| Constraint | Detail |
|-----------|--------|
| Backend runtime | Python 3.12+, FastAPI 0.111+, SQLAlchemy 2.0+, Pydantic 2.x |
| Dependency manager | `uv` (not pip directly) |
| Financial arithmetic | Integer cents throughout — never float; `amount_cents: int` |
| Database | SQLite via SQLAlchemy ORM; Alembic for migrations; `render_as_batch=True` |
| PDF parsing | Not relevant to Phase 3 |
| Frontend stack | React 18, TypeScript 5, Vite 5, TanStack Query 5, Tailwind 4, shadcn v4 |
| shadcn version | v4 — uses `@base-ui/react` primitives, NOT `@radix-ui`. Dialog/Select/Popover APIs differ from shadcn v2/v3 docs |
| Tailwind version | v4 — OKLCH color format in CSS variables; `@tailwindcss/vite` plugin |
| Component pattern | Popover+Command for comboboxes; Table/Card/Badge/Button/Input/Select as established |
| Auth | `X-API-Key` header; all routers use `Depends(api_key_auth)` |
| Layered architecture | API router → Service → (Repository if needed) → SQLAlchemy model |
| No over-engineering | v1 scope only; flat categories; no ML categorisation |

---

## Standard Stack

### Core — Backend New Work

| Library | Version | Purpose | Status |
|---------|---------|---------|--------|
| FastAPI | 0.111+ | New router: `category_rules.py`, `transaction_splits.py` | Already installed [VERIFIED: codebase] |
| SQLAlchemy | 2.0+ | ORM — `CategoryRule`, `TransactionSplit` models already defined | Already installed [VERIFIED: codebase] |
| Pydantic | 2.x | New schemas: `CategoryRuleRead`, `CategoryRuleCreate`, `CategoryRuleUpdate`, `TransactionSplitCreate`, `TransactionSplitUpdate` | Already installed [VERIFIED: codebase] |
| `CategorizationService` | — | `apply_rules_to_transaction()`, `categorize_all_uncategorized()` — fully implemented | Already in `backend/app/services/categorization_service.py` [VERIFIED: codebase] |
| `TransactionService` | — | `list()` with all filters + pagination already wired | Already in `backend/app/services/transaction_service.py` [VERIFIED: codebase] |

### Core — Frontend New Work

| Library | Version | Purpose | Status |
|---------|---------|---------|--------|
| TanStack Query | 5.x | `useQuery` + `useMutation` for rules page and splits | Already installed [VERIFIED: codebase] |
| shadcn `sonner` | latest | Toast for D-04 retroactive categorisation feedback | Needs `npx shadcn add sonner` [VERIFIED: UI-SPEC.md] |
| lucide-react | existing | `ChevronRight`, `ListFilter`, `Pencil`, `Trash2`, `Plus` icons | Already installed [VERIFIED: codebase] |
| shadcn `AlertDialog` | existing | Delete rule confirmation | Already installed [VERIFIED: component inventory in UI-SPEC.md] |

### Supporting

| Library | Version | Purpose |
|---------|---------|---------|
| `python-dateutil` | 2.9+ | Date parsing — already installed from Phase 2, no new work |
| `pytest` + `pytest-asyncio` | 8.x / 0.23+ | Tests for new endpoints | Already installed [VERIFIED: codebase] |

**Installation (net new):**
```bash
# Frontend only — one new shadcn component
cd frontend && npx shadcn add sonner
```

No new backend packages required.

---

## Architecture Patterns

### Existing Pattern: FastAPI Router + Service

All existing routers follow this exact structure. New routers for phase 3 MUST match it.

```python
# Source: backend/app/api/v1/categories.py (verified pattern)
router = APIRouter(prefix="/api/v1/category-rules", tags=["category-rules"])

@router.get("/", response_model=list[CategoryRuleRead])
def list_category_rules(
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> list[CategoryRuleRead]:
    ...

@router.post("/", response_model=CategoryRuleCreateResponse, status_code=status.HTTP_201_CREATED)
def create_category_rule(
    data: CategoryRuleCreate,
    db: Session = Depends(get_db),
    _: str = Depends(api_key_auth),
) -> CategoryRuleCreateResponse:
    # 1. Create rule
    # 2. Call CategorizationService(db).categorize_all_uncategorized()
    # 3. Return rule + categorized_count in response body
    ...
```

### Pattern: CategoryRule CRUD API

The `CategoryRule` model is fully defined with `id`, `pattern`, `category_id`, `priority`, `deleted_at`. Soft-delete via `SoftDeleteMixin`. No Alembic migration is needed — table exists.

**Recommended endpoint shape:**
- `GET  /api/v1/category-rules/` — list all active rules, ordered by `priority ASC`
- `POST /api/v1/category-rules/` — create rule, auto-apply to uncategorised, return `{rule, categorized_count}`
- `PATCH /api/v1/category-rules/{id}` — update pattern, category, or priority
- `DELETE /api/v1/category-rules/{id}` — soft-delete (set `deleted_at`)

**Create response schema (Claude's discretion):**
```python
class CategoryRuleCreateResponse(BaseModel):
    rule: CategoryRuleRead
    categorized_count: int
```
This is the cleanest way to surface the D-04 count without a separate endpoint.

### Pattern: TransactionSplit CRUD API

The `TransactionSplit` model has `transaction_id`, `category_id`, `amount_cents`, `memo`. Soft-delete via `SoftDeleteMixin`. No migration needed.

**Recommended endpoint shape (sub-resource):**
- `GET  /api/v1/transactions/{id}/splits` — list splits for a transaction (already returned on transaction read, but explicit endpoint simplifies write flow)
- `POST /api/v1/transactions/{id}/splits` — create a split
- `PUT  /api/v1/transactions/{id}/splits` — replace all splits atomically (simplest for the "two splits only" use case — delete all, re-insert)
- `DELETE /api/v1/transactions/{id}/splits/{split_id}` — delete a single split

**Why PUT for replace:** The UI always operates on the pair (interest + principal). A single PUT with both splits atomically replaces whatever was there, avoiding partial-state bugs.

**Split validation rule (D-05 specific requirement):**
```python
# In the service layer, not the API layer
total = sum(s.amount_cents for s in splits_data)
if total != transaction.amount_cents:
    raise ValueError("Splits must sum to transaction total")
```
Return HTTP 422 with a clear detail message if validation fails.

### Pattern: TanStack Query for Mutations + Cache Invalidation

```typescript
// Source: frontend/src/pages/TransactionsPage.tsx (verified pattern)
const createRuleMutation = useMutation({
  mutationFn: (data: CategoryRuleCreate) => createCategoryRule(data),
  onSuccess: (response) => {
    queryClient.invalidateQueries({ queryKey: ['category-rules'] });
    queryClient.invalidateQueries({ queryKey: ['transactions'] }); // rule may have categorised transactions
    toast.success(`${response.categorized_count} transaction(s) categorised`);
  },
});
```

The `toast` function comes from `sonner` via `import { toast } from 'sonner'`. The `<Toaster />` component must be mounted once in `App.tsx` or `Shell.tsx`.

### Pattern: Load More with Cursor State

```typescript
// Accumulate pages client-side — no React Query infinite query needed given load-more semantics
const [offset, setOffset] = useState(0);
const [allTransactions, setAllTransactions] = useState<TransactionRead[]>([]);
const LIMIT = 50;

// On query success, append new page to accumulated list
// When response.length < LIMIT, hide load-more button
```

`useQuery` with `enabled` can be used, or a straightforward `useEffect` accumulation. The pattern does NOT need TanStack Query's `useInfiniteQuery` since the trigger is user-initiated (button click), not scroll-based.

**Important:** When any filter changes (search, account, category, dates), reset `offset` to 0 and clear `allTransactions`. Otherwise stale pages from the previous filter remain visible.

### Pattern: Expandable Row State

```typescript
// Per-row expand state — local component state, not query cache
const [expandedRows, setExpandedRows] = useState<Set<string>>(new Set());

const toggleRow = (id: string) => {
  setExpandedRows(prev => {
    const next = new Set(prev);
    next.has(id) ? next.delete(id) : next.add(id);
    return next;
  });
};
```

A transaction row is expandable when its `account_type` is a loan account type, OR when it already has `splits.length > 0`. The expand column (24px wide) is only rendered for these rows — all other rows have an empty cell in that column to preserve table alignment.

**Critical:** The `TransactionRead` schema already includes `splits: list[TransactionSplitRead]` with `id`, `category_id`, `amount_cents`, `memo`. The frontend does NOT need a separate splits fetch — it reads from the transaction object already in the query cache.

### Pattern: Routing — Add Rules Page

```typescript
// Source: frontend/src/App.tsx (verified)
// Add alongside existing routes:
<Route path="/rules" element={<RulesPage />} />
// Default redirect: change to /transactions or keep /accounts — no change required
```

```tsx
// Source: frontend/src/components/Shell.tsx (verified)
// Add NavItem between Transactions and Settings icon:
<NavItem 
  to="/rules" 
  label="Rules" 
  icon={<ListFilter className="h-4 w-4" />} 
  active={location.pathname === '/rules'} 
/>
```

### Anti-Patterns to Avoid

- **Float for split amounts:** `TransactionSplit.amount_cents` is `int`. Never accept float from API. Validate in Pydantic schema with `conint(ge=0)` or at minimum type `int`.
- **Calling `categorize_all_uncategorized()` from the frontend:** This must happen server-side in the POST handler. Do not expose a separate `/apply-rules` endpoint for Phase 3.
- **Skipping soft-delete on rule deletion:** `CategoryRule` uses `SoftDeleteMixin`. Deletion must set `deleted_at`, not `db.delete()`. The global soft-delete filter in `do_orm_execute` will then exclude it from all future queries automatically.
- **Not invalidating `transactions` query after rule creation:** After a new rule auto-categorises transactions, the transaction list in the UI shows stale categories. Always invalidate `['transactions']` on rule create success.
- **Mutating `allTransactions` directly in load-more:** Use `setAllTransactions(prev => [...prev, ...newPage])` — spread into new array to trigger re-render.
- **Rendering chevron column for all rows:** Only loan-account transactions have splits. Rendering the expand control on every row wastes space and confuses the user. Filter by account type or `transaction.splits.length > 0`.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Toast notifications | Custom toast component | `sonner` via shadcn | Stacking, auto-dismiss, success/error variants — dozens of edge cases |
| Combobox with search | Custom select + input | `Popover + Command` (existing `CategoryPicker`) | Already built in TransactionsPage.tsx; reuse exact component |
| Regex safety | Try/catch-free regex eval | Existing `CategorizationService` pattern (try/except re.error → fallback substring) | Invalid user-entered patterns are common; the fallback already handles it |
| Optimistic UI for category change | Manual local state | TanStack Query mutation + `invalidateQueries` | Already working in TransactionsPage; same pattern for rules page |
| Alert confirmation dialogs | Custom modal | shadcn `AlertDialog` | Already installed; consistent with design system |

---

## Existing Assets — What NOT to Rebuild

This is the most important section for planning. The following are already production-ready:

| Asset | File | What it Does | How Phase 3 Uses It |
|-------|------|-------------|---------------------|
| `TransactionService.list()` | `backend/app/services/transaction_service.py` | Full filter + pagination (all params including `start_date`, `end_date`, `limit`, `offset`) | Frontend just needs to wire the date inputs and load-more state |
| `CategorizationService.categorize_all_uncategorized()` | `backend/app/services/categorization_service.py` | Returns count of transactions categorised | Call from POST `/api/v1/category-rules/` handler |
| `CategorizationService.apply_rules_to_transaction()` | same | Applies rules to single transaction | Already wired in `import_service.py` — TRAN-05 may already pass |
| `GET /api/v1/transactions/` | `backend/app/api/v1/transactions.py` | List with all filters | Already supports all Phase 3 filter params |
| `PATCH /api/v1/transactions/{id}` | same | Manual categorisation | Already works — TRAN-02 backend is complete |
| `TransactionRead` schema | `backend/app/schemas/transaction.py` | Includes `splits: list[TransactionSplitRead]` | Split data already flows from backend to frontend |
| `CategoryPicker` component | `frontend/src/pages/TransactionsPage.tsx` | Popover+Command combobox | Reuse verbatim on Rules page for rule category field |
| Filter bar skeleton | `frontend/src/pages/TransactionsPage.tsx` | 4-column grid filter card | Add 2 date inputs → extend to 5-6 columns |
| `getTransactions()` | `frontend/src/api/transactions.ts` | Typed API call with all filter params | `TransactionFilter` interface already includes `start_date`, `end_date`, `limit`, `offset` |

---

## New Work Inventory (What Must Be Built)

### Backend

| Item | Type | Notes |
|------|------|-------|
| `backend/app/schemas/category_rule.py` | New file | `CategoryRuleRead`, `CategoryRuleCreate`, `CategoryRuleUpdate`, `CategoryRuleCreateResponse` (includes `categorized_count`) |
| `backend/app/services/category_rule_service.py` | New file | `list()`, `create()`, `update()`, `delete()` — thin service over ORM |
| `backend/app/api/v1/category_rules.py` | New file | 4 endpoints; POST calls `categorize_all_uncategorized()` |
| `backend/app/schemas/transaction_split.py` | New file | `TransactionSplitCreate`, `TransactionSplitUpdate` — `TransactionSplitRead` already exists in `transaction.py` |
| `backend/app/services/transaction_split_service.py` | New file | `list()`, `replace_all()` (atomic PUT), `delete()` + sum validation |
| `backend/app/api/v1/transaction_splits.py` | New file | Sub-resource under `/api/v1/transactions/{id}/splits` |
| `backend/app/main.py` | Edit | Include 2 new routers |

No Alembic migration is needed. All tables (`category_rule`, `transaction_split`) were created in Phase 1.

### Frontend

| Item | Type | Notes |
|------|------|-------|
| `frontend/src/api/category_rules.ts` | New file | `listCategoryRules`, `createCategoryRule`, `updateCategoryRule`, `deleteCategoryRule` |
| `frontend/src/api/transaction_splits.ts` | New file | `replaceSplits`, `deleteSplit` |
| `frontend/src/pages/RulesPage.tsx` | New file | Rules page per UI-SPEC |
| `frontend/src/pages/TransactionsPage.tsx` | Edit | Add date inputs, load-more, expandable split rows, column reorder |
| `frontend/src/App.tsx` | Edit | Add `/rules` route |
| `frontend/src/components/Shell.tsx` | Edit | Add "Rules" nav item |
| `frontend/src/main.tsx` or `App.tsx` | Edit | Mount `<Toaster />` from sonner |

---

## Common Pitfalls

### Pitfall 1: Filter Reset on Load More
**What goes wrong:** User applies a date filter, then presses "Load more". The `offset` increments but the previous accumulated transactions were for a different filter state, mixing results.
**Why it happens:** `allTransactions` state accumulates pages but isn't cleared when filters change.
**How to avoid:** `useEffect` watching `[search, accountId, categoryId, startDate, endDate]` — reset `offset` to 0 and `setAllTransactions([])` whenever any filter changes.
**Warning signs:** Duplicate transactions visible, or transactions from wrong date range appearing after "Load more".

### Pitfall 2: shadcn v4 API Differences
**What goes wrong:** Using radix-ui-compatible prop names on shadcn v4 components (e.g., `asChild`, `onCheckedChange` on components that now use base-ui API).
**Why it happens:** Most online shadcn examples target v2/v3. This project uses v4 (confirmed in STATE.md: "shadcn v4 uses @base-ui/react primitives").
**How to avoid:** Reference the existing working components (TransactionsPage, AccountsPage) as the source of truth for prop usage. Do not copy from external tutorials.
**Warning signs:** TypeScript errors on component props, runtime warnings about unknown props.

### Pitfall 3: Split Sum Validation Only on Frontend
**What goes wrong:** Split validation (interest + principal = transaction total) is only checked in the UI, not the API. A bug or direct API call can store invalid splits.
**Why it happens:** Convenience — it's easier to show the validation error in the UI.
**How to avoid:** Validate in `TransactionSplitService.replace_all()` — raise `ValueError` → caught by API → return HTTP 422. UI also validates for fast feedback (no round-trip).
**Warning signs:** Database has splits that don't sum to the parent transaction amount.

### Pitfall 4: Stale Transaction List After Rule Creation
**What goes wrong:** User creates a rule, sees "12 transactions categorised" toast, but the transaction list still shows those 12 as uncategorised.
**Why it happens:** TanStack Query cache for `['transactions', ...]` isn't invalidated after rule creation.
**How to avoid:** `queryClient.invalidateQueries({ queryKey: ['transactions'] })` in `onSuccess` of the create rule mutation.

### Pitfall 5: Missing Router Registration
**What goes wrong:** New category rules or splits endpoints return 404.
**Why it happens:** Forgetting to add `app.include_router(category_rules_router)` and `app.include_router(transaction_splits_router)` in `backend/app/main.py`.
**How to avoid:** Plan explicitly includes `main.py` edit as a task step.

### Pitfall 6: TRAN-05 Already Works — Don't Break It
**What goes wrong:** Import auto-categorisation (TRAN-05) stops working after Phase 3 changes.
**Why it happens:** `CategorizationService.apply_rules_to_transaction()` is called during import. If the service is refactored as part of Phase 3, the import pipeline may break.
**How to avoid:** Do not modify `CategorizationService` — only add calls to it from the new category rules API. Verify TRAN-05 still passes after all changes by re-importing a test PDF.

---

## API Shape Reference

### Category Rules

```
GET  /api/v1/category-rules/
     → list[CategoryRuleRead]  (ordered by priority ASC)

POST /api/v1/category-rules/
     body: { pattern: str, category_id: UUID, priority: int = 100 }
     → CategoryRuleCreateResponse { rule: CategoryRuleRead, categorized_count: int }
     side effect: calls categorize_all_uncategorized() before returning

PATCH /api/v1/category-rules/{id}
     body: { pattern?: str, category_id?: UUID, priority?: int }
     → CategoryRuleRead

DELETE /api/v1/category-rules/{id}
     → 204 No Content
     side effect: soft-delete (sets deleted_at)
```

### Transaction Splits

```
GET  /api/v1/transactions/{id}/splits
     → list[TransactionSplitRead]
     (also already returned on GET /api/v1/transactions/ via eager load)

PUT  /api/v1/transactions/{id}/splits
     body: [{ category_id: UUID, amount_cents: int, memo?: str }]
     → list[TransactionSplitRead]
     validation: sum(amount_cents) must equal transaction.amount_cents
     side effect: delete all existing splits, insert new set atomically

DELETE /api/v1/transactions/{id}/splits/{split_id}
     → 204 No Content
```

### Transaction — No New Endpoints Needed
`GET /api/v1/transactions/` and `PATCH /api/v1/transactions/{id}` already handle all TRAN-01 through TRAN-04 needs.

---

## Validation Architecture

`nyquist_validation` is `false` in `.planning/config.json`. Formal test files are not required as a phase gate. However, the following manual verification steps map each success criterion to a concrete check:

| Success Criterion | Verification Step |
|------------------|------------------|
| SC-1: Paginated transaction list with all columns, all filters | Load `/transactions` with 0, 50, and 100+ transactions. Verify date range inputs filter correctly. Verify "Load 50 more" button appears/disappears. |
| SC-2: Category change reflected immediately | Change category on one transaction; confirm transaction list and (future) category aggregates update without page reload. |
| SC-3: Create rule → auto-applies → toast shows count | Create rule matching 3 known uncategorised transactions; verify toast shows "3 transactions categorised"; reload transactions page; verify those 3 show the new category. Import a new statement; verify matching transactions arrive pre-categorised. |
| SC-4: Loan split display | On a loan repayment row: click chevron → sub-rows appear with "Interest" and "Principal" labels and correct amounts. Verify sum equals parent amount_cents. |

**Existing test files that cover Phase 3 overlap:**
- `backend/tests/test_account_api.py` — tests the TestClient + in-memory SQLite pattern to reuse
- The test pattern (FastAPI TestClient, in-memory SQLite, model imports, `get_db` override) is established and must be followed for any new backend tests written

---

## State of the Art

| What | Status | Notes |
|------|--------|-------|
| `CategorizationService` | Complete — Phase 3 only exposes it via API | Regex with fallback to substring — already handles invalid patterns gracefully |
| `TransactionService.list()` | Complete — Phase 3 only wires frontend to existing params | All filter/pagination params already implemented |
| `TransactionRead` schema with splits | Complete — no schema changes needed | `splits` array already included in the response |
| `CategoryRule` model | Complete — no migration needed | `id`, `pattern`, `category_id`, `priority`, soft-delete all present |
| `TransactionSplit` model | Complete — no migration needed | `id`, `transaction_id`, `category_id`, `amount_cents`, `memo`, soft-delete all present |
| `CategoryPicker` component | Complete — reuse verbatim | Popover+Command, handles `isLoading`, `onChange`, `value` |

---

## Environment Availability

Step 2.6: SKIPPED — Phase 3 has no external dependencies beyond those already confirmed operational in Phases 1 and 2 (Python 3.12+, Node, SQLite). No new tools, services, or CLIs are required.

---

## Open Questions

1. **Does TRAN-05 already pass?**
   - What we know: `CategorizationService.apply_rules_to_transaction()` exists and `import_service.py` likely calls it, but this was not verified in the import service file during this research session.
   - What's unclear: Whether `import_service.py` currently calls the categorisation service, or whether that wire-up is still pending.
   - Recommendation: Plan should include a verification step — read `import_service.py` before planning the import integration task. If already wired, TRAN-05 may require no backend changes.

2. **Which account types trigger the expand column?**
   - What we know: `TransactionSplit` is for loan repayments. The `Transaction` model does not store `account_type` directly — it stores `account_id`.
   - What's unclear: Whether the frontend should show the expand chevron only for transactions belonging to loan accounts (requires joining account type), or for any transaction that already has `splits.length > 0`, or both.
   - Recommendation: Show chevron when `transaction.splits.length > 0` OR when the account (looked up from the accounts query already in the component) has `account_type === 'LOAN'`. This avoids any new API call.

3. **`CategoryRuleCreateResponse` — confirm shape with planner**
   - This is under Claude's Discretion, but it affects the API contract.
   - Recommendation: Use `{ rule: CategoryRuleRead, categorized_count: int }` as documented above. Simple, self-describing.

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `import_service.py` already calls `apply_rules_to_transaction()` during import | Open Questions / TRAN-05 | If not wired, TRAN-05 requires an additional task in the import pipeline |
| A2 | All `CategoryRule` and `TransactionSplit` tables exist in the database from Phase 1 migrations | New Work Inventory | If tables are missing, an Alembic migration is needed before any service code can run |

---

## Sources

### Primary (HIGH confidence — verified directly from codebase)
- `backend/app/services/categorization_service.py` — full implementation verified
- `backend/app/services/transaction_service.py` — full filter/pagination implementation verified
- `backend/app/models/transaction.py`, `category_rule.py`, `transaction_split.py`, `category.py` — all model fields verified
- `backend/app/api/v1/transactions.py`, `categories.py` — existing router patterns verified
- `backend/app/schemas/transaction.py` — `TransactionSplitRead` already in schema verified
- `backend/app/main.py` — router registration pattern verified
- `frontend/src/pages/TransactionsPage.tsx` — CategoryPicker, filter bar, mutation pattern verified
- `frontend/src/components/Shell.tsx` — NavItem pattern verified
- `frontend/src/App.tsx` — routing pattern verified
- `frontend/src/api/transactions.ts` — TransactionFilter interface verified (includes all needed params)
- `.planning/phases/03-transaction-management-and-categorisation/03-CONTEXT.md` — all decisions
- `.planning/phases/03-transaction-management-and-categorisation/03-UI-SPEC.md` — component inventory and interaction contracts
- `.planning/config.json` — `nyquist_validation: false` confirmed

### Secondary (MEDIUM confidence)
- STATE.md: "shadcn v4 uses @base-ui/react primitives" — confirmed from Phase 2 accumulated context
- STATE.md: "Tailwind v4 uses OKLCH color format" — confirmed from Phase 2 accumulated context

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — verified directly from installed dependencies in codebase
- Architecture patterns: HIGH — verified by reading existing implementations; Phase 3 follows exact same patterns
- New work inventory: HIGH — verified by checking every file that exists and does not exist
- Pitfalls: HIGH — derived from reading actual code, not general knowledge
- UI spec: HIGH — verified directly from UI-SPEC.md

**Research date:** 2026-04-04
**Valid until:** 2026-05-04 (stable stack, no fast-moving dependencies)
