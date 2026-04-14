# Phase 05-01 SUMMARY: Backend Infrastructure

## Goal
Implement the backend infrastructure for bulk uploads and statement lifecycle tracking, including account auto-detection via identifiers and gap detection logic.

## Status
- **Schema Migration**: Added `account_identifier` to `Account` and `period_start`/`period_end` to `ImportBatch`.
- **Discovery API**: `POST /api/v1/imports/discover` implemented to extract PDF metadata without importing.
- **Smart Import**: `ImportService.import_pdf` now supports auto-routing via `account_identifier`.
- **Gap Detection**: `GapService` and `GET /api/v1/accounts/{id}/gaps` implemented to identify holes in statement history.
- **FNB Adapter**: Updated to extract account numbers from PDF headers.

## Verification
- [x] alembic upgrade head
- [x] pytest backend/tests (Discovery and Gap logic verified)
- [x] Manual discovery test with FNB PDF.

## Next Steps
- Implement frontend UI (Phase 05-02).
