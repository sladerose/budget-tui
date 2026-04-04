# Phase 02: PDF Ingestion and Account Management - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.

**Date:** 2026-04-01
**Phase:** 02 — PDF Ingestion and Account Management

---

## Areas Discussed

### 1. Banks & Parsers

**Q: Which banks do you have statements from that need to work in Phase 2?**
Options: FNB only / FNB + others
→ Selected: FNB + others

**Follow-up (free text):** All major South African banks — FNB, Absa, Standard Bank, Nedbank, Capitec. No sample PDFs for non-FNB banks at this time.

**Q: How should unrecognised bank formats be handled?**
Options: Reject with clear error / Best-effort parse
→ Selected: Reject with clear error

**Decision captured:** Write FNB adapter now (samples available). Establish adapter interface for all SA banks. Non-FNB adapters deferred until sample PDFs exist. Unknown formats → "Unsupported bank format" error.

---

### 2. Account Setup Flow

**Q: How does a user link a PDF to an account?**
Options: User selects account at upload / Auto-detect from PDF
→ Selected: User selects account at upload (Recommended)

**Q: How does a user create accounts?**
Options: Manual form — create before uploading / Created on first import
→ Selected: Manual form — create before uploading (Recommended)

**Decision captured:** Explicit account creation via form. Upload form shows account dropdown. No auto-detect magic.

---

### 3. Import Response & Feedback

**Q: What does a successful import return to the user?**
Options: Counts + reconciliation summary / Counts + full transaction preview
→ Selected: Counts + reconciliation summary (Recommended)

**Q: If the balance doesn't reconcile, what happens?**
Options: Warn but allow / Block import
→ Selected: Warn but allow (Recommended)

**Decision captured:** Import returns "X added, Y skipped" + reconciliation status. Balance mismatch warns but does not block.

---

### 4. Account List UI

**Q: How should accounts be organised in the unified household view?**
Options: Grouped by type / Flat list
→ Selected: Grouped by type (Recommended)

**Q: What information shows per account in the list?**
Options: Name, balance, last import date / Name, balance, institution, last import date
→ Selected: Name, balance, institution, last import date

**Decision captured:** Sections by type (Transaction / Savings / Loans). Each card shows name, balance, institution, last import date.

---

## Summary

All four gray areas resolved with recommended defaults. No scope creep noted. Three items deferred to future phases: non-FNB adapters (no samples), CSV import (v2), OCR (v2).
