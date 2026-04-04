---
phase: 02-pdf-ingestion-and-account-management
plan: 04
subsystem: ui
tags: [react, shadcn, tailwind, lucide-react, tanstack-query, axios, multipart-form-data]

requires:
  - phase: 02-pdf-ingestion-and-account-management/02-03
    provides: Frontend accounts UI foundation (AccountsPage, AccountCard, shadcn components)

provides:
  - uploadStatement() typed API function in src/api/imports.ts
  - ImportForm component: Modal with PDF dropzone, upload state, and error handling
  - ImportResult component: Success display with N added/skipped counts and Reconciliation badge
  - Automated balance refresh in AccountsPage after successful import

affects:
  - Phase 3 (Transaction list): Now that we can import, we need a way to see the transactions themselves.
  - Phase 2 Success Criteria: All met.

tech-stack:
  added:
    - axios (used for multipart/form-data upload)
    - lucide-react (icons for dropzone and errors)
  patterns:
    - Multipart Upload: useMutation + FormData for PDF binary transmission
    - Reconciliation Badge: Visual feedback on balance consistency from server ImportResult
    - Error Mapping: Mapping specific backend HTTP 409/422 errors to user-friendly copy

key-files:
  created:
    - frontend/src/api/imports.ts
    - frontend/src/components/ImportForm.tsx
    - frontend/src/components/ImportResult.tsx
  modified:
    - frontend/src/pages/AccountsPage.tsx (integration)
    - frontend/src/components/AccountCard.tsx (refactor)
    - frontend/src/lib/utils.ts (refactor)

key-decisions:
  - "Refactored formatZAR() into src/lib/utils.ts to avoid duplication between card and result views"
  - "Implemented onOpenChange delay (200ms) to reset form state AFTER dialog closes to avoid visual flicker"
  - "Used AxiosError typing to safely access backend 'detail' field for error messages"

requirements-completed: [IMPT-01, ACCT-02, ACCT-05]

duration: 10min
completed: 2026-04-04
---

# Phase 02 Plan 04: Upload UI Summary

**PDF upload modal with dropzone, upload spinner, and import result display (counts + reconciliation badge) integrated into AccountsPage.**

## Performance

- **Duration:** ~10 min
- **Started:** 2026-04-04T12:23:17Z
- **Completed:** 2026-04-04T12:28:47Z
- **Tasks:** 1 (+ build verification)
- **Files modified:** 5

## Accomplishments
- **Upload Modal**: Built `ImportForm` using shadcn `Dialog`, featuring a dashed dropzone for PDF statements.
- **API Integration**: Created `uploadStatement` API client using `multipart/form-data` and `Axios`.
- **Result Display**: Built `ImportResult` with a green "Reconciled" badge (or yellow "Discrepancy" badge) based on backend balance checks.
- **Auto-Sync**: Wired `onSuccess` callback to invalidate TanStack Query `accounts` cache, ensuring the account list updates immediately after import.
- **Error Handling**: Implemented specific UIs for duplicate file (409), scanned PDF (422), and unsupported formats (422).

## Files Created/Modified

- `frontend/src/api/imports.ts` - API client for statement ingestion
- `frontend/src/components/ImportForm.tsx` - Upload modal with drag-and-drop
- `frontend/src/components/ImportResult.tsx` - Visual feedback for import results
- `frontend/src/pages/AccountsPage.tsx` - Integrated the new upload modal
- `frontend/src/components/AccountCard.tsx` - Refactored to use shared currency helper
- `frontend/src/lib/utils.ts` - Added `formatZAR` shared helper

## Decisions Made

- **Shared Utils**: `formatZAR` was moved to `lib/utils.ts` to ensure consistency between the `AccountCard` (bank balance) and `ImportResult` (opening/closing/discrepancy balances).
- **Form Reset**: State reset (file clearing) is delayed until after the modal closes to prevent the UI from "jumping" while the dialog is still fading out.
- **Error Mapping**: The backend's specific `detail` strings are used to provide the user with actionable advice (e.g., "Upload a text-based PDF").

## User Setup Required
None. Feature is fully operational.

## Next Phase Readiness
- Statement ingestion loop is complete.
- Data exists in the database!
- **Phase 3 (Transaction Management)** is ready to begin. We need a `/transactions` page to show what was imported.

---
*Phase: 02-pdf-ingestion-and-account-management*
*Completed: 2026-04-04*
