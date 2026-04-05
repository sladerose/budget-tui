# Project Retrospective: Household Budget Platform

## Milestone: v1.0 — MVP

**Shipped:** 2026-04-05
**Phases:** 4 | **Plans:** 12

### What Was Built
- **Foundation**: FastAPI backend and Vite/React/Tailwind 4 frontend scaffold with SQLAlchemy/Alembic database layer.
- **Data Ingestion**: Robust PDF parser for multi-account bank statements with automated reconciliation.
- **Categorisation**: Transaction rules engine supporting keyword matching and manual overrides.
- **Reporting**: Interactive dashboard featuring Net Worth history, Cash Flow (Income vs Expenses), and category-level spending trends.
- **Budgeting**: Monthly target setting per category with color-coded budget-vs-actual tracking.

### What Worked
- **Bank-Adapter Pattern**: Abstracting the PDF parsing logic made adding support for new statement formats straightforward.
- **Tailwind 4 + Vite**: Extremely fast iteration cycle on the frontend with minimal configuration.
- **Rules Engine Priority**: Adding a priority field to category rules early on prevented ambiguous matching issues as the rule list grew.

### What Was Inefficient
- **Manual Mapping**: Delaying the sync of REQUIREMENTS.md and ROADMAP.md until the end of the milestone created extra work during archival. Synchronizing these after each phase is faster.
- **Recharts Typing**: Spent significant time fighting Recharts v2 TypeScript definitions. The `any` workaround was necessary but feels brittle.

### Key Lessons
- **PDF Word-Coordinates**: Using `pdfplumber` to extract words with exact coordinates is far more reliable for bank statements than simple text extraction, especially for right-aligned currency columns.
- **WAL Mode**: Enabling SQLite WAL mode is essential for avoiding "Database is locked" errors when running background imports alongside API traffic.

### Cost Observations
- Total plans completed: 12
- Average duration per plan: ~2 hours
- Model mix: Heavy emphasis on quality-focused models for core data logic.

---
## Cross-Milestone Trends

| Milestone | Date | Plans | LOC (Total) | Status |
|-----------|------|-------|-------------|--------|
| v1.0 MVP  | 2026-04-05 | 12 | ~4,500 | Complete |
