# Architecture Patterns

**Domain:** Household budgeting web application
**Researched:** 2026-04-01

---

## Recommended Architecture

A five-layer architecture where each layer has a single, well-defined responsibility and dependencies flow strictly downward. No layer may import from a layer above it.

```
┌─────────────────────────────────────────────────┐
│  Layer 5: Presentation                          │
│  React SPA — pages, charts, forms, tables       │
├─────────────────────────────────────────────────┤
│  Layer 4: Application                           │
│  Next.js API routes — orchestration, auth,      │
│  validation, response shaping                   │
├─────────────────────────────────────────────────┤
│  Layer 3: Domain                                │
│  Business logic — categorisation engine,        │
│  budget calculations, net-worth aggregation,    │
│  loan amortisation                              │
├─────────────────────────────────────────────────┤
│  Layer 2: Persistence                           │
│  Drizzle ORM + PostgreSQL — repositories,       │
│  queries, migrations                            │
├─────────────────────────────────────────────────┤
│  Layer 1: Ingestion                             │
│  PDF parser pipeline — per-institution parsers, │
│  normalisation, deduplication, import batches   │
└─────────────────────────────────────────────────┘
```

---

## Layer Descriptions

### Layer 1: Ingestion

Responsible for accepting raw bank statement files, extracting structured transaction data, and writing a normalised, deduplicated result set to persistence. It knows nothing about budgets, categories, or domain rules.

**Components:**
- `FileReceiver` — accepts multipart upload, validates MIME type (application/pdf), writes to temp storage
- `InstitutionRouter` — inspects the PDF header/metadata and routes to the correct parser
- `ParserRegistry` — map of institution identifier → parser implementation
- Per-institution parsers (e.g., `ANZChequeParser`, `WestpacSavingsParser`, `CommonwealthHomeLoanParser`) — each implements a common `BankStatementParser` interface
- `TransactionNormaliser` — maps raw parsed rows to the canonical `RawTransaction` shape
- `DeduplicationService` — generates a deterministic hash per transaction and filters against existing records
- `ImportBatchWriter` — persists the import batch record and all accepted transactions in a single database transaction

**Interface contract for parsers:**

```typescript
interface BankStatementParser {
  canParse(pdfMetadata: PDFMetadata): boolean;
  parse(pdfBuffer: Buffer): Promise<RawTransaction[]>;
}

interface RawTransaction {
  date: string;           // ISO 8601
  description: string;
  amount: number;         // positive = credit, negative = debit
  balance: number | null;
  reference: string | null;
  rawText: string;        // preserved for dedup hashing
}
```

### Layer 2: Persistence

Owns all database access. Application and Domain layers call repository functions — they never construct SQL directly.

**Components:**
- Drizzle schema definitions (one file per table)
- Repository modules (e.g., `transactionRepository`, `accountRepository`, `budgetRepository`)
- Migration runner (Drizzle Kit)
- Database connection pool (single shared pool instance)

### Layer 3: Domain

Pure business logic. No I/O, no HTTP, no database calls. All functions are deterministic given their inputs.

**Components:**
- `CategorisingEngine` — applies `category_rules` (regex/keyword rules) to a transaction description; returns a category match or null
- `BudgetCalculator` — compares actual spend against budget allocations for a given period
- `NetWorthAggregator` — sums asset account balances minus liability account balances at a point in time
- `LoanAmortisationService` — calculates remaining principal, interest paid, projected payoff date from loan terms and snapshot history
- `SpendingAnalyser` — groups transactions by category and period, produces summary totals

### Layer 4: Application

Orchestrates domain and persistence. Handles HTTP concerns: authentication, input validation, error mapping, response shaping.

**Components:**
- Next.js API route handlers (one file per resource group)
- `AuthMiddleware` — validates session token (NextAuth.js)
- `InputValidator` — Zod schemas co-located with each route
- `ImportOrchestrator` — coordinates Layer 1 pipeline stages and triggers post-import categorisation
- `ReportingService` — assembles multi-query report payloads before returning to client

### Layer 5: Presentation

React components consuming the application API. No business logic lives here.

**Components:**
- Page components (Dashboard, Accounts, Transactions, Budgets, Reports, Import)
- Chart components (Recharts-based: spending by category, net worth over time, loan paydown curve)
- Data-fetching hooks (TanStack Query, one hook per API endpoint)
- Form components (React Hook Form + Zod validation mirroring server schemas)

---

## Component Boundaries

| Component | Responsibility | May Call | Must Not Call |
|-----------|---------------|----------|---------------|
| API Route Handler | HTTP in/out, auth, validation | Domain layer, Repositories | PDF parsers directly |
| ImportOrchestrator | Pipeline coordination | FileReceiver, InstitutionRouter, ImportBatchWriter, CategorisingEngine | HTTP layer |
| CategorisingEngine | Rule matching | (pure function, no deps) | Repositories, HTTP |
| BudgetCalculator | Budget vs actual | (pure function) | Repositories, HTTP |
| LoanAmortisationService | Loan maths | (pure function) | Repositories, HTTP |
| Per-institution Parser | PDF → RawTransaction[] | pdf-parse or pdfjs | Database, HTTP |
| Repository functions | SQL queries | Drizzle ORM, DB pool | Domain logic, HTTP |
| React components | Render UI | TanStack Query hooks | Repositories, Domain directly |

---

## Data Flows

### Import Path (PDF upload → categorised transactions)

```
Browser
  → POST /api/import (multipart, PDF file + accountId)
    → AuthMiddleware (verify session)
    → InputValidator (file size, MIME, accountId exists)
    → ImportOrchestrator
        → FileReceiver (write to /tmp, return path)
        → InstitutionRouter.detect(pdfBuffer)
            → ParserRegistry.getParser(institutionId)
        → parser.parse(pdfBuffer) → RawTransaction[]
        → TransactionNormaliser.normalise(raw[]) → NormalisedTransaction[]
        → DeduplicationService.filter(normalised[], accountId)
            → transactionRepository.findHashes(accountId)
            → returns: { toInsert[], duplicateCount }
        → ImportBatchWriter.write(batchMeta, toInsert[])
            → BEGIN TRANSACTION
            → insert import_batches row
            → bulk insert transactions rows
            → COMMIT
        → CategorisingEngine.categoriseBatch(toInsert[])
            → categoryRuleRepository.findAll()
            → for each transaction: match rules, return categoryId or null
        → transactionRepository.bulkUpdateCategories(matches[])
    → return ImportResult { imported, duplicates, uncategorised }
  ← 200 JSON response
```

### Read / Query Path (dashboard and reports)

```
Browser
  → GET /api/reports/spending?from=2026-01-01&to=2026-03-31&accountIds[]=1
    → AuthMiddleware
    → InputValidator (date range, accountIds belong to user)
    → ReportingService.getSpendingReport(params)
        → transactionRepository.findByPeriodAndAccounts(params)
        → SpendingAnalyser.summariseByCategory(transactions[])
        → budgetRepository.findByPeriod(params)
        → BudgetCalculator.compare(actuals, budgets)
    → shape response
  ← 200 JSON { categories[], totals, budgetComparison[] }

Browser
  → GET /api/net-worth?asOf=2026-03-31
    → accountRepository.findAllWithLatestSnapshot(userId, asOf)
    → NetWorthAggregator.calculate(accounts[])
  ← 200 JSON { assets, liabilities, netWorth, breakdown[] }
```

### Loan Calculation Path

```
Browser
  → GET /api/accounts/:id/loan-summary
    → AuthMiddleware
    → accountRepository.findById(id) — must be type 'home_loan' or 'vehicle_finance'
    → accountSnapshotRepository.findLatestN(accountId, limit=24)
    → LoanAmortisationService.calculate({
        originalPrincipal,
        annualInterestRate,
        monthlyRepayment,
        startDate,
        snapshots[]
      })
      → returns: {
          currentBalance,
          totalInterestPaid,
          totalPrincipalPaid,
          projectedPayoffDate,
          amortisationSchedule[]
        }
  ← 200 JSON loan summary
```

---

## Build Order

Dependencies drive this order. Each step has a clear deliverable and no unsatisfied dependency.

| Step | Deliverable | Depends On |
|------|-------------|------------|
| 1 | Project scaffold: Next.js, TypeScript, ESLint, Prettier | — |
| 2 | Database setup: PostgreSQL (Docker Compose), Drizzle ORM, migration tooling | Step 1 |
| 3 | Core schema: accounts, categories, transactions tables + initial migration | Step 2 |
| 4 | Extended schema: category_rules, budgets, import_batches, account_snapshots + migration | Step 3 |
| 5 | Repository layer: typed query functions for all tables | Step 4 |
| 6 | PDF ingestion pipeline: parser interface, InstitutionRouter, first parser (one institution), DeduplicationService, ImportBatchWriter | Step 5 |
| 7 | Domain layer: CategorisingEngine, SpendingAnalyser, BudgetCalculator, LoanAmortisationService, NetWorthAggregator | Step 5 |
| 8 | Auth: NextAuth.js session, user table, protected route middleware | Step 5 |
| 9 | Application API routes: import, accounts CRUD, transactions list/edit, categories CRUD | Steps 6, 7, 8 |
| 10 | Reporting API routes: spending report, budget comparison, net worth, loan summary | Steps 7, 9 |
| 11 | Presentation: dashboard, accounts, transactions, import pages with data-fetching hooks | Step 10 |
| 12 | Additional institution parsers, rule management UI, snapshot scheduler | Step 11 |

---

## Database Schema

### `accounts`

```sql
CREATE TABLE accounts (
  id            SERIAL PRIMARY KEY,
  user_id       INTEGER NOT NULL REFERENCES users(id),
  name          TEXT NOT NULL,
  institution   TEXT NOT NULL,            -- e.g. 'anz', 'westpac', 'commonwealth'
  type          TEXT NOT NULL,            -- 'cheque' | 'savings' | 'home_loan' | 'vehicle_finance'
  currency      CHAR(3) NOT NULL DEFAULT 'AUD',
  is_active     BOOLEAN NOT NULL DEFAULT TRUE,
  -- Loan-specific fields (nullable for non-loan accounts)
  original_principal   NUMERIC(14,2),
  annual_interest_rate NUMERIC(6,4),
  monthly_repayment    NUMERIC(14,2),
  loan_start_date      DATE,
  loan_term_months     INTEGER,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### `transactions`

```sql
CREATE TABLE transactions (
  id              SERIAL PRIMARY KEY,
  account_id      INTEGER NOT NULL REFERENCES accounts(id),
  import_batch_id INTEGER NOT NULL REFERENCES import_batches(id),
  date            DATE NOT NULL,
  description     TEXT NOT NULL,
  amount          NUMERIC(14,2) NOT NULL,   -- negative = debit
  balance         NUMERIC(14,2),
  reference       TEXT,
  category_id     INTEGER REFERENCES categories(id),
  is_transfer     BOOLEAN NOT NULL DEFAULT FALSE,
  dedup_hash      TEXT NOT NULL,
  notes           TEXT,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (account_id, dedup_hash)
);

CREATE INDEX idx_transactions_account_date ON transactions(account_id, date);
CREATE INDEX idx_transactions_category ON transactions(category_id);
```

### `categories`

```sql
CREATE TABLE categories (
  id          SERIAL PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id),
  name        TEXT NOT NULL,
  parent_id   INTEGER REFERENCES categories(id),  -- supports one level of nesting
  colour      CHAR(7),                            -- hex colour for UI
  icon        TEXT,
  is_system   BOOLEAN NOT NULL DEFAULT FALSE,     -- system categories cannot be deleted
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (user_id, name)
);
```

### `category_rules`

```sql
CREATE TABLE category_rules (
  id            SERIAL PRIMARY KEY,
  user_id       INTEGER NOT NULL REFERENCES users(id),
  category_id   INTEGER NOT NULL REFERENCES categories(id),
  match_type    TEXT NOT NULL,    -- 'contains' | 'starts_with' | 'regex'
  match_value   TEXT NOT NULL,    -- the pattern string
  priority      INTEGER NOT NULL DEFAULT 100,   -- lower = evaluated first
  is_active     BOOLEAN NOT NULL DEFAULT TRUE,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_category_rules_user_priority ON category_rules(user_id, priority);
```

### `budgets`

```sql
CREATE TABLE budgets (
  id          SERIAL PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id),
  category_id INTEGER NOT NULL REFERENCES categories(id),
  period_type TEXT NOT NULL,           -- 'monthly' | 'annual'
  amount      NUMERIC(14,2) NOT NULL,
  valid_from  DATE NOT NULL,
  valid_to    DATE,                    -- NULL = current/ongoing
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (user_id, category_id, period_type, valid_from)
);
```

### `import_batches`

```sql
CREATE TABLE import_batches (
  id              SERIAL PRIMARY KEY,
  account_id      INTEGER NOT NULL REFERENCES accounts(id),
  user_id         INTEGER NOT NULL REFERENCES users(id),
  file_name       TEXT NOT NULL,
  file_hash       TEXT NOT NULL,      -- SHA-256 of the uploaded PDF, prevents re-importing
  institution     TEXT NOT NULL,
  parser_version  TEXT NOT NULL,      -- semver of the parser used
  row_count       INTEGER NOT NULL,
  duplicate_count INTEGER NOT NULL DEFAULT 0,
  status          TEXT NOT NULL,      -- 'pending' | 'complete' | 'failed'
  error_message   TEXT,
  imported_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (account_id, file_hash)
);
```

### `account_snapshots`

```sql
CREATE TABLE account_snapshots (
  id          SERIAL PRIMARY KEY,
  account_id  INTEGER NOT NULL REFERENCES accounts(id),
  snapshot_date DATE NOT NULL,
  balance     NUMERIC(14,2) NOT NULL,
  source      TEXT NOT NULL,    -- 'import' | 'manual'
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (account_id, snapshot_date)
);

CREATE INDEX idx_account_snapshots_account_date ON account_snapshots(account_id, snapshot_date DESC);
```

---

## PDF Parsing Pipeline Design

### Parser-per-Institution Strategy

Each bank produces PDFs in a proprietary layout. A single generic parser invariably breaks on edge cases. The correct approach is one parser per institution, each implementing the `BankStatementParser` interface and responsible only for its own format.

**Discovery mechanism:** The `InstitutionRouter` attempts to identify the institution before selecting a parser.

```
Priority 1: PDF metadata author/creator field  →  exact string match
Priority 2: First-page text pattern matching   →  regex against known header strings
Priority 3: User-supplied institution hint     →  passed in upload form
Fallback:   Error — user must specify manually
```

**Adding a new institution:**
1. Create `src/ingestion/parsers/[institution].parser.ts`
2. Implement `BankStatementParser`
3. Register in `ParserRegistry` with the institution's identifier string
4. Write unit tests with real (anonymised) PDF fixtures

**Parser versioning:** Each parser carries a `version` string (semver). The version is stored in `import_batches.parser_version`. When a parser is updated due to a format change, old batches can be re-processed by comparing versions.

### Deduplication

Transactions are deduplicated within an account using a deterministic hash.

**Hash inputs (concatenated, then SHA-256):**

```
accountId + date + description + amount + balance (if present)
```

`balance` is included when available because some banks repeat identical description+amount on the same date (e.g., direct debits). If balance is absent (some credit card formats), the hash is still sufficiently unique in practice for normal statement data.

The `UNIQUE (account_id, dedup_hash)` constraint in the `transactions` table enforces deduplication at the database level as a final safety net. The application-level pre-filter avoids wasting a batch insert on known duplicates.

**PDF-level deduplication:** The `UNIQUE (account_id, file_hash)` constraint on `import_batches` prevents the same PDF from being processed twice.

### Handling Multi-page Statements

Parsers must treat the document as a single stream. Page boundaries are artefacts of rendering — a transaction row may split across a page boundary in text-extraction order. Parsers should:
1. Extract all text from all pages before attempting to parse rows
2. Join continuation lines using amount-column alignment heuristics
3. Discard header/footer repetitions (detected by matching known header patterns on each page)

---

## Anti-Patterns to Avoid

### Anti-Pattern 1: One Generic PDF Parser

**What goes wrong:** A single parser tries to handle all institutions via heuristics. It works for the first institution, partially works for the second, and silently produces wrong data for the third. Debugging is a forensic exercise.

**Why it happens:** Seems like the DRY approach. In reality, statement formats vary too much.

**Instead:** Parser-per-institution with a shared interface. Accept the duplication. Each parser is independently testable with real fixtures.

---

### Anti-Pattern 2: Business Logic in API Routes

**What goes wrong:** Budget calculations, categorisation rules, and loan maths are written inline inside Next.js route handlers. They become impossible to unit-test without spinning up HTTP, and get duplicated when the same logic is needed in a second route.

**Why it happens:** Feels faster at first. The cost compounds.

**Instead:** All business logic lives in the Domain layer (Layer 3). API routes do only: auth check, input validation, call domain/repository functions, shape response.

---

### Anti-Pattern 3: Categorising at Query Time

**What goes wrong:** Category matching runs on every report query, scanning all transactions through rule evaluation. Performance degrades as transaction volume grows. Rule changes appear to retroactively affect all history in unexpected ways.

**Why it happens:** Feels flexible — "always uses current rules."

**Instead:** Categorise at import time. Store `category_id` on the transaction row. Provide an explicit "re-categorise" action that the user can trigger after editing rules. This makes behaviour predictable and keeps queries fast.

---

### Anti-Pattern 4: Storing Derived Loan Balances Only

**What goes wrong:** The app stores only a running balance on the loan account, calculated from repayment history. When a parser bug is found and a batch is corrected, the balance history is corrupted and difficult to reconstruct.

**Why it happens:** Seems simpler than tracking snapshots.

**Instead:** Store `account_snapshots` with the balance as reported by the bank statement at each import. Treat the statement balance as the ground truth. Use snapshots as inputs to `LoanAmortisationService` rather than deriving everything from transaction history.

---

### Anti-Pattern 5: Client-side Category Rule Evaluation

**What goes wrong:** Category rules are downloaded to the browser and evaluated in JavaScript to provide live feedback. Rules get out of sync with server state, users see different categories in the UI vs. reports, and sensitive rule data is exposed to the client.

**Why it happens:** Trying to reduce round-trips for an interactive categorisation UI.

**Instead:** Rule matching runs server-side only. The UI can call a lightweight `POST /api/categories/test-rule` endpoint to preview matches for a given rule before saving. No rule logic ships to the browser.

---

### Anti-Pattern 6: No Import Audit Trail

**What goes wrong:** Imported transactions can be traced back to nothing. When a user reports "this transaction appeared twice" or "my balance is wrong," there is no way to determine which file introduced it or which parser version was used.

**Why it happens:** The `import_batches` table feels like overhead.

**Instead:** Every transaction row must reference an `import_batch_id`. Every batch records the file hash, parser version, row count, and outcome. This is the minimum viable audit trail for a financial application.

---

## Scalability Considerations

| Concern | Single user / small data | Multi-user / growing | At scale |
|---------|--------------------------|----------------------|----------|
| Transaction query speed | In-memory fine | Index on `(account_id, date)` critical | Partition `transactions` by year |
| PDF parsing | Synchronous in-process | Move to background job queue (BullMQ) | Dedicated worker pool |
| Report generation | Synchronous | Acceptable | Materialised views for aggregates |
| Snapshot storage | One row per import | Monthly compaction job | Partition by account + year |
| File storage | Local /tmp | Object storage (S3-compatible) | Same — already correct |

For a household application serving one to a few users, the synchronous in-process approach (Steps 1–11 of the build order) is correct. Do not introduce a job queue prematurely — it adds operational complexity that is not warranted until PDF processing exceeds ~5 seconds reliably.

---

## Sources

- Drizzle ORM documentation: https://orm.drizzle.team/docs/overview
- Next.js App Router documentation: https://nextjs.org/docs
- pdf-parse npm package: https://www.npmjs.com/package/pdf-parse
- PostgreSQL index documentation: https://www.postgresql.org/docs/current/indexes.html
- Confidence: MEDIUM — architecture patterns are well-established; institution-specific parser behaviour is based on general PDF structure knowledge and community reports, not live bank PDF inspection.
