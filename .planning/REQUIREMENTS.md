# Requirements: Household Budget Platform

## Milestone v1.1: Ingestion & Lifecycle

### Bulk Ingestion (BULK)
- [ ] **BULK-01**: User can select and upload multiple PDF statements simultaneously via drag-and-drop or file picker.
- [ ] **BULK-02**: User sees a real-time upload queue with individual file progress and statuses (Success, Duplicate, Error).
- [ ] **BULK-03**: System continues processing the remaining batch if an individual file fails (e.g., scanned PDF or unsupported bank).
- [ ] **BULK-04**: User sees a consolidated post-import summary (Total Transactions Added vs. Total Duplicates Skipped).

### Lifecycle Tracking (GAP)
- [ ] **GAP-01**: System provides an API to scan `import_batches` and identify missing statement months for an account.
- [ ] **GAP-02**: User sees a visual "Completeness Tracker" (12-month grid) per account to identify statement gaps.
- [ ] **GAP-03**: User can trigger the upload dialog directly for a "Missing" month from the tracker UI.

---

## Validated (v1.0)

### Foundation (FNDN)
- ✓ **FNDN-01**: Project scaffolding with FastAPI, Vite, and SQLite (WAL mode).
- ✓ **FNDN-02**: Database schema for Accounts, Transactions, Rules, and Snapshots.

### Ingestion (IMPT)
- ✓ **IMPT-01**: PDF parsing for FNB transaction/savings account statements.
- ✓ **IMPT-02**: Automated closing balance reconciliation.
- ✓ **IMPT-03**: SHA-256 file-level and transaction-level deduplication.

### Categorisation (CATG)
- ✓ **CATG-01**: Rules engine for automated transaction keyword matching.
- ✓ **CATG-02**: Manual category assignment and split support.

### Reporting (REPT)
- ✓ **REPT-01**: Net Worth history (Assets vs. Liabilities) area chart.
- ✓ **REPT-02**: Cash Flow (Income vs. Expenses) monthly bar chart.
- ✓ **REPT-03**: Interactive category spending trends area chart.

### Budgeting (BUDG)
- ✓ **BUDG-01**: Monthly category target setting and tracking with visual indicators.

---

## Out of Scope
- **Live Bank API Sync**: PDF import is the primary ingestion method for v1.
- **Multi-user RBAC**: System remains a single household pooled view.
- **Mobile Native**: PWA/Web-first approach.
