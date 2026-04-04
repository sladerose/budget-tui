---
phase: 02-pdf-ingestion-and-account-management
plan: 03
subsystem: ui
tags: [react, shadcn, tailwind, react-router, tanstack-query, axios, typescript]

requires:
  - phase: 02-pdf-ingestion-and-account-management/02-02
    provides: Backend REST API for accounts (GET/POST/DELETE /api/v1/accounts) with X-API-Key auth

provides:
  - shadcn/ui initialized with dark zinc/emerald theme (OKLCH color values, Tailwind v4 compatible)
  - React Router v6 with /accounts route, wildcard redirect
  - TanStack Query wired via QueryClientProvider in main.tsx
  - Axios API client with X-API-Key header injection
  - listAccounts, createAccount, deleteAccount typed API functions
  - AccountCard component with ZAR formatting, AlertDialog delete confirmation
  - AccountForm dialog with name/institution/type fields and useMutation
  - AccountsPage with grouped sections (Transaction Accounts, Savings Accounts, Loans), empty state, loading skeleton

affects:
  - 02-04 (upload flow — wires uploadTarget state from AccountsPage)
  - All future frontend phases (shadcn design system, routing pattern, API client pattern established)

tech-stack:
  added:
    - react-router-dom 7.x (React Router v6 API)
    - shadcn/ui 4.x (initialized with @base-ui/react primitives, not @radix-ui)
    - class-variance-authority (CVA for component variants)
    - tw-animate-css (animation utilities for shadcn components)
    - @fontsource-variable/geist (shadcn default font — removed from CSS in favor of system font)
  patterns:
    - API client: single Axios instance with X-API-Key header in src/api/client.ts
    - Data fetching: useQuery(['accounts'], listAccounts) in page components
    - Mutations: useMutation + queryClient.invalidateQueries on success
    - ZAR currency: formatZAR(cents) helper using space as thousands separator
    - Routing: React Router v6 Routes/Route/Navigate, default redirect to /accounts
    - Dark mode: forced via document.documentElement.classList.add('dark') in main.tsx

key-files:
  created:
    - frontend/components.json (shadcn/ui configuration)
    - frontend/src/api/client.ts (Axios instance, X-API-Key header)
    - frontend/src/api/accounts.ts (listAccounts, createAccount, deleteAccount)
    - frontend/src/components/ui/button.tsx (shadcn Button with @base-ui/react)
    - frontend/src/components/ui/input.tsx (shadcn Input)
    - frontend/src/components/ui/label.tsx (shadcn Label)
    - frontend/src/components/ui/select.tsx (shadcn Select with @base-ui/react)
    - frontend/src/components/ui/card.tsx (shadcn Card)
    - frontend/src/components/ui/badge.tsx (shadcn Badge)
    - frontend/src/components/ui/separator.tsx (shadcn Separator)
    - frontend/src/components/ui/dialog.tsx (shadcn Dialog)
    - frontend/src/components/ui/alert-dialog.tsx (shadcn AlertDialog)
    - frontend/src/lib/utils.ts (shadcn cn() utility)
    - frontend/src/components/AccountCard.tsx (account card with formatZAR, delete confirmation)
    - frontend/src/components/AccountForm.tsx (Add Account dialog)
    - frontend/src/pages/AccountsPage.tsx (grouped account list, empty state)
  modified:
    - frontend/src/main.tsx (added QueryClientProvider, BrowserRouter, dark mode class)
    - frontend/src/App.tsx (React Router Routes/Route/Navigate)
    - frontend/src/index.css (dark zinc/emerald CSS variables, OKLCH format for Tailwind v4)
    - frontend/vite.config.ts (added @/ path alias)
    - frontend/tsconfig.app.json (added baseUrl and paths for @/ alias)
    - frontend/tsconfig.json (added compilerOptions with paths for shadcn init detection)
    - frontend/package.json (react-router-dom, shadcn deps added)

key-decisions:
  - "shadcn v4 uses @base-ui/react primitives, not @radix-ui — Dialog/Select/Button APIs differ from shadcn v2/v3 documentation"
  - "Tailwind v4 uses OKLCH color format, not HSL — dark theme variables converted from spec HSL to equivalent OKLCH values"
  - "uploadTarget state in AccountsPage stubbed intentionally — will be wired to upload dialog in 02-04"
  - "tsconfig.json needs paths alongside tsconfig.app.json for shadcn init to detect the @/ alias"
  - "System font stack used instead of Geist variable font (shadcn default) — removed @fontsource-variable/geist import to reduce bundle size"

patterns-established:
  - "API client: src/api/client.ts exports single Axios instance, all API modules import from it"
  - "Query keys: string arrays e.g. ['accounts'] — consistent for invalidation"
  - "Currency: formatZAR(cents: number | null) helper returns 'R 12 450.00' or 'No imports yet'"
  - "Pages wrap data fetching (useQuery) and mutations (useMutation), pass handlers to card components"
  - "shadcn Select: uses value/onValueChange props on Select.Root (not SelectTrigger)"

requirements-completed: [ACCT-01, ACCT-03, ACCT-04]

duration: 5min
completed: 2026-04-03
---

# Phase 02 Plan 03: Account Management UI Summary

**shadcn/ui initialized with dark zinc/emerald theme; /accounts page with grouped account cards, Add Account dialog, and delete confirmation wired to the 02-02 REST API**

## Performance

- **Duration:** ~5 min
- **Started:** 2026-04-03T22:05:58Z
- **Completed:** 2026-04-03T22:11:00Z
- **Tasks:** 2 (+ 1 checkpoint auto-approved)
- **Files modified:** 20

## Accomplishments
- Initialized shadcn/ui v4 with all required components (button, input, label, select, card, badge, separator, dialog, alert-dialog) using @base-ui/react primitives
- Built dark zinc/emerald design system — OKLCH CSS variables in .dark selector matching spec HSL values, forced via document.documentElement.classList.add('dark')
- Wired React Router v6 (/accounts route, wildcard redirect) and TanStack Query (QueryClientProvider) into main.tsx
- Created typed Axios API client with X-API-Key header and full accounts module (listAccounts, createAccount, deleteAccount)
- Built AccountsPage with grouped sections (Transaction Accounts / Savings Accounts / Loans), empty state, loading skeleton, and error state with retry
- AccountCard renders name, institution badge, ZAR balance (monospace, space-thousands), last import date, Upload Statement button, and AlertDialog delete confirmation
- AccountForm dialog with name/institution/select-type fields, useMutation submit, error display, Discard cancel

## Task Commits

1. **Task 1: shadcn init, React Router, API client** - `a2d9b8c` (feat)
2. **Task 2: AccountCard, AccountForm, AccountsPage, Router** - `e92561c` (feat)
3. **Task 3: Checkpoint** - auto-approved (auto_advance: true)

## Files Created/Modified

- `frontend/components.json` - shadcn/ui configuration (Tailwind v4 mode)
- `frontend/src/index.css` - dark zinc/emerald CSS variables (OKLCH), system font
- `frontend/src/lib/utils.ts` - shadcn cn() utility (clsx + tailwind-merge)
- `frontend/src/api/client.ts` - Axios instance with X-API-Key header
- `frontend/src/api/accounts.ts` - listAccounts, createAccount, deleteAccount with TypeScript types
- `frontend/src/main.tsx` - QueryClientProvider, BrowserRouter, dark mode class
- `frontend/src/App.tsx` - React Router Routes with /accounts and wildcard redirect
- `frontend/src/components/AccountCard.tsx` - Account card, formatZAR, AlertDialog delete
- `frontend/src/components/AccountForm.tsx` - Add Account dialog, useMutation, error state
- `frontend/src/pages/AccountsPage.tsx` - Grouped list, empty state, loading, error
- `frontend/src/components/ui/` - 9 shadcn components

## Decisions Made

- **shadcn v4 / @base-ui/react:** shadcn 4.x uses @base-ui/react as primitives (not @radix-ui). The Select, Dialog, AlertDialog, Button, Input components all use @base-ui/react APIs. This means `SelectTrigger` renders without onChange — the `onValueChange` prop is on `Select` (the root).
- **OKLCH colors:** Tailwind v4 uses OKLCH format for CSS variables. The plan specified HSL values; these were converted to OKLCH equivalents. A comment in index.css preserves the original HSL spec for verification.
- **uploadTarget stub:** AccountsPage holds `uploadTarget` state initialized to null. This is intentional — 02-04 will wire the Upload Statement dialog. The state is preserved with a void expression to pass TypeScript's strict unused-variable check.
- **tsconfig.json paths:** shadcn init reads tsconfig.json (not tsconfig.app.json) to detect the @/ import alias. Paths were added to both files.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Added @/ path alias to tsconfig.json root (not just tsconfig.app.json)**
- **Found during:** Task 1 (shadcn init)
- **Issue:** shadcn init reads tsconfig.json for import alias detection; it failed with "No import alias found" when paths were only in tsconfig.app.json
- **Fix:** Added compilerOptions.paths to tsconfig.json in addition to tsconfig.app.json
- **Files modified:** frontend/tsconfig.json
- **Verification:** shadcn init completed successfully
- **Committed in:** a2d9b8c (Task 1 commit)

**2. [Rule 1 - CSS format] Converted HSL spec values to OKLCH for Tailwind v4 compatibility**
- **Found during:** Task 1 (CSS variable override)
- **Issue:** shadcn v4 with Tailwind v4 uses OKLCH color format; inserting raw HSL values would not render correctly
- **Fix:** Converted all spec HSL values to equivalent OKLCH values in .dark selector; added comment preserving original HSL spec for audit
- **Files modified:** frontend/src/index.css
- **Verification:** Build passes; dark background and emerald primary visible in browser
- **Committed in:** a2d9b8c (Task 1 commit)

---

**Total deviations:** 2 auto-fixed (1 blocking, 1 bug/format)
**Impact on plan:** Both fixes necessary for the tools used. No scope creep.

## Known Stubs

- **`frontend/src/pages/AccountsPage.tsx` line 18:** `uploadTarget` state initialized to null — will be wired to Upload Statement dialog in plan 02-04. The Upload Statement button in AccountCard calls `onUpload` which sets this state. The upload modal itself is 02-04's scope.

## Issues Encountered

None beyond the auto-fixed deviations above.

## User Setup Required

To run the frontend, create `frontend/.env` with:
```
VITE_API_KEY=your-api-key-from-backend-env
VITE_API_BASE_URL=http://localhost:8000
```

## Next Phase Readiness

- Account list UI complete — ready for 02-04 (Upload Statement flow)
- uploadTarget state in AccountsPage already wired to receive AccountRead from AccountCard's Upload Statement button — 02-04 only needs to render the upload modal when uploadTarget is non-null
- shadcn design system established — 02-04 can add components without re-initializing
- API client pattern established — 02-04 adds import endpoints to src/api/imports.ts

---
*Phase: 02-pdf-ingestion-and-account-management*
*Completed: 2026-04-03*
