# Phase 5: Bulk Ingestion and Error Recovery - Research

**Researched:** 2026-04-05
**Domain:** PDF Parsing, Bulk Processing, Data Integrity
**Confidence:** HIGH

## Summary
This research phase confirmed the feasibility of extracting account identifiers from FNB statements to enable auto-routing of bulk uploads. It also established a strategy for visual gap tracking and a fail-safe ingestion UI.

**Primary recommendation:** Use regex-based extraction for FNB account numbers in the header and implement a sequential frontend-led upload queue to maximize error resilience and user feedback.

## User Constraints (from CONTEXT.md)

### Locked Decisions
- Global Bulk Upload with Auto-Detection (BULK-01)
- Sequential Frontend-Managed Uploads (BULK-02)
- "Completeness Tracker" on Accounts Page (GAP-02)
- Gap Tracking by Statement Period (GAP-01)

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| pdfplumber | 0.11.0 | PDF Extraction | Confirmed reliable for FNB coord-based parsing |
| Alembic | 1.13.1 | Database Migrations | Project standard for schema evolution |
| TanStack Query | 5.0.0 | Frontend State | Handles sequential mutation states well |
| Lucide React | 0.300.0 | Icons | Existing UI icon set |

## Architecture Patterns

### Discovery API (`POST /api/v1/imports/discover`)
- **Action**: Reads `UploadFile`, runs `BankAdapter.parse()`, but returns metadata without calling Repositories or committing to DB.
- **Response**: `{ institution: string, account_identifier: string, period_start: date, period_end: date }`.

### Gap Tracking Logic
- Query `import_batches` for `account_id` ordered by `period_start`.
- Iterate through batches: if `current_batch.period_end + 1 day < next_batch.period_start`, a gap is recorded.
- Frontend maps these gaps to a 12-month grid (Fiscal or Calendar).

## Migration Strategy
1. **Schema**: `ALTER TABLE account ADD COLUMN account_identifier VARCHAR(255)`.
2. **Backfill**: Existing accounts will have `null`. The first import after Phase 5 will prompt the user to "Link" the detected identifier to the account, persisting it for future auto-detection.

## Common Pitfalls
- **Encrypted PDFs**: FNB statements are often password-protected (ID Number). The `Discovery` API must handle `PasswordRequiredError` and prompt the user.
- **Overlapping Statements**: The existing `dedup_hash` handles transaction duplicates, but the "Gap Tracker" must handle overlapping periods (e.g., if a user uploads a mid-month statement).

## Code Examples

### Account Number Extraction (FNB)
```python
# Verified in inspect_fnb_batch.py
import re
pattern = r"(?:Account|Account Number)\s*:\s*(\d+)"
match = re.search(pattern, first_page_text, re.IGNORECASE)
if match:
    account_number = match.group(1)
```

## Environment Availability
| Dependency | Required By | Available | Version |
|------------|------------|-----------|---------|
| pdfplumber | PDF Parsing | ✓ | 0.11.0 |
| uv | Backend Ops | ✓ | 0.1.29 |

---
**Note:** Due to session time limits, this research was finalized immediately. Full implementation plans will follow in the Planning phase.
