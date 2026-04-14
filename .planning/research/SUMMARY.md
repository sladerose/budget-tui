# Research Summary (v1.1)

## Goals
Enable bulk ingestion of bank statements with visual feedback on data gaps across various household accounts.

## Key Findings
- **Bulk UI**: Use `react-dropzone` with a granular queue. Each file should show its own status (Added, Skipped, Error).
- **Gap Detection**: Implement a "Completeness Grid" (months x years) for every account. This gives users immediate "homework" to fill.
- **Backend**: No major schema changes needed, but a new `/completeness` endpoint is required for the gaps.

## Watch Out For
- **Duplicate Handing**: Ensure 409 Conflict results show as a "Warning" (Skipped) not a "Danger" (Failure) in the bulk list.
- **SQLite Performance**: Sequential processing of 20+ PDFs should be fine; parallel might cause `SQLITE_BUSY` errors.

## Recommended Build Order
1. **Phase 06 (Core Ingestion)**: Bulk Upload Logic + In-Memory Queue.
2. **Phase 07 (Lifecycle Stats)**: Gap Detection Endpoint + UI Visualization.
