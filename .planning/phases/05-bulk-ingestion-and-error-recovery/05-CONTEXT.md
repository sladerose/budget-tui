# Phase 5 & 6 Context: Bulk Ingestion and Lifecycle Tracking

## Status
- **Phase 4 (Reporting)**: Completed and verified.
- **Phase 5 (Bulk Ingestion)**: Initializing.
- **Phase 6 (Gap Tracking)**: Initializing (to be planned/executed alongside Phase 5 for cohesive UX).

## Decisions

### 1. Global Bulk Upload with Auto-Detection (BULK-01)
- **Decision**: Users can drag and drop multiple PDF statements into a central "Bulk Import" area (or a dedicated "Bulk" tab in the upload dialog).
- **Implementation**:
    - The `Account` model will be extended to include an `account_identifier` (e.g., masked account number like `...1234` or full number if available in PDF).
    - `BankAdapter` interface will be updated to extract this identifier from the PDF header.
    - `ImportService` will use this identifier to resolve the correct `account_id` automatically.
    - If an account is not found, the user will be prompted to "Link" the detected account number to an existing account (or create a new one).

### 2. Sequential Frontend-Managed Uploads (BULK-02)
- **Decision**: The frontend will manage the upload queue, iterating through files one-by-one and calling the existing `/api/v1/imports` endpoint.
- **Rationale**: 
    - Provides real-time granular progress (e.g., "Processing file 3 of 12").
    - Natural support for "Fail-Safe Carry-On" logic: if file 2 fails, the loop simply proceeds to file 3.
    - Simplifies backend logic by reusing the existing atomic import transaction.
- **UI**: A dedicated "Upload Queue" drawer or modal showing status (Pending, Uploading, Success, Error, Duplicate) for each file.

### 3. "Completeness Tracker" on Accounts Page (GAP-02)
- **Decision**: The tracker will live directly on the `AccountsPage`, integrated into each `AccountCard`.
- **UI**: A 12-month mini-grid (or dot-map) showing which months have statements.
- **Interaction**: Clicking a "Missing" month opens the upload dialog pre-configured for that account/period.

### 4. Gap Tracking by Statement Period (GAP-01)
- **Decision**: Gaps will be identified based on the `period_start` and `period_end` of imported batches, rather than simple calendar months.
- **Algorithm**:
    - Query `import_batches` for an account.
    - Identify holes between `period_end` of batch N and `period_start` of batch N+1.
    - For FNB (current primary target), we will use the existing date inference logic to confirm coverage.

## Reusable Patterns
- **Toast Notifications**: Use existing `sonner` toasts for batch completion summaries.
- **Import Service**: Reuse `ImportService.import_pdf` for the core parsing/storage logic.
- **Shadcn UI**: Reuse `Dialog`, `Button`, and `Alert` components.

## Gray Areas Resolved
- [x] **Auto-detection**: Yes, via account number extraction.
- [x] **Concurrency**: Sequential frontend-led is preferred for UX.
- [x] **Placement**: On the Accounts Page.
- [x] **Gap Logic**: Statement-period based.

## Next Steps for Researchers/Planners
1. **Research**: Identify where FNB puts the account number in the PDF (header area) and how to extract it reliably using `pdfplumber`.
2. **Strategy**: Plan the migration to add `account_identifier` to the `Account` model.
3. **Execution**: Implement the "Discovery" API that reads a PDF and returns the detected account metadata without performing an import.
