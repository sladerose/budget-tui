# Milestones

## v1.0 v1.0 MVP (Shipped: 2026-04-05)

**Phases completed:** 4 phases, 11 plans, 16 tasks

**Key accomplishments:**

- FastAPI skeleton with X-API-KEY auth and Pydantic settings, plus React 19 + Vite 8 + Tailwind 4 frontend scaffold with TanStack Query
- Seven SQLAlchemy models with UUID PKs, integer-cent money fields, dedup_hash unique constraint, and Transaction -> ImportBatch audit trail
- Alembic migration system configured with SQLite WAL mode, global soft-delete filter, and /health endpoint wired to live database connectivity check — all verified by passing pytest suite
- pdfplumber word-coordinate FNB parser with BankAdapter ABC, Cr/Dr transaction classification, year-boundary date inference, and exact reconciliation across all 12 real statements
- FastAPI account CRUD and PDF import API wired to SQLAlchemy — transactions land in SQLite with file-hash dedup, per-row savepoint dedup, closing-balance snapshots, and reconciliation; 23 tests pass
- shadcn/ui initialized with dark zinc/emerald theme; /accounts page with grouped account cards, Add Account dialog, and delete confirmation wired to the 02-02 REST API
- PDF upload modal with dropzone, upload spinner, and import result display (counts + reconciliation badge) integrated into AccountsPage.
- Execution Date:
- Execution Date:
- Execution Date:
- Execution Date:

---
