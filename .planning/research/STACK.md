# Research: Stack & Architecture (v1.1)

## Stack

### Proposed Additions
- **react-dropzone**: Industry standard for multi-file dragging and selection.
- **lucide-react**: Use `FileText`, `CheckCircle`, `AlertCircle`, `Loader2` for row statuses.
- **framer-motion**: (Optional) For smooth list entry/removal in the upload queue.

## Architecture

### Gap Detection
- New Backend Endpoint: `GET /api/v1/accounts/{id}/completeness`.
- Logic:
    1. Query all `ImportBatch` records for the account.
    2. Group by `strftime('%Y-%m', date_range_start)`.
    3. Compare against user-defined "Account Start Date" (or earliest transaction) to identify missing months.
    4. Return JSON map: `{ "2024-01": "full", "2024-02": "missing", ... }`.

### Bulk Upload Coordinator
- Frontend `BulkUploadProvider` or logic in `ImportForm`:
    - Maintains a `Map<File, Status>`.
    - Iterates sequentially through files using `async/await`.
    - Handles `conflict` (409) as "Duplicate found, skipping" (not a failure).
    - Handles `scanned/unsupported` (422) as "Incompatible file".

## Pitfalls

- **SQLite WAL and Concurrency**: Even with WAL, parallel backend calls from 20 concurrent uploads *could* hit locking. Sequential frontend processing avoids this and is more manageable.
- **Browser Memory**: Uploading 50 PDFs at once; ensure we aren't loading all into memory as `base64` strings. Handle as `Blob`/`File` objects.
- **Incomplete Months**: A statement that ends mid-month might look like a gap. We need to handle overlapping dates carefully.
