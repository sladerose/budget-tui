# Technology Stack

**Project:** Household Budget Platform
**Researched:** 2026-04-01
**Research method:** Training knowledge (cutoff August 2025) — web search unavailable during this session. Versions flagged LOW confidence must be verified against PyPI/npm before use.

---

## Recommended Stack

### Backend

| Technology | Recommended Version | Purpose | Confidence |
|------------|---------------------|---------|------------|
| Python | 3.12+ | Runtime | HIGH |
| FastAPI | 0.111+ | REST API framework | HIGH |
| SQLAlchemy | 2.0+ | ORM / database access | HIGH |
| Alembic | 1.13+ | Database migrations | HIGH |
| Pydantic | 2.x | Data validation, settings | HIGH |
| uvicorn | 0.29+ | ASGI server | HIGH |

**Why Python over Node/Go:**
PDF parsing is the core ingestion mechanism. The Python ecosystem (pdfplumber, camelot, pypdf) has no meaningful equivalent in Node.js or Go. Choosing a language with weaker PDF tooling to get a marginally "better" web framework is the wrong tradeoff for this project. Python wins on PDF, data wrangling, and future ML-based categorisation if needed.

**Why FastAPI over Django/Flask:**
- Django brings ORM, admin, auth, and session management — all of which you either don't need (no multi-user auth for a personal household app) or will replace anyway. Heavyweight for a JSON API.
- Flask has no async support, no built-in validation, and requires stitching together more packages.
- FastAPI gives you async, automatic OpenAPI docs, Pydantic validation, and a lean surface area. For a personal project where you own both ends (API + frontend), this is the right fit.

### Database

| Technology | Recommended Version | Purpose | Confidence |
|------------|---------------------|---------|------------|
| SQLite | 3.45+ (bundled with Python 3.12) | Primary datastore | HIGH |
| SQLAlchemy | 2.0+ | ORM layer over SQLite (or Postgres if you scale) | HIGH |

**Why SQLite:**
This is a single-household app. You will never have concurrent writes from multiple users. SQLite is:
- Zero infrastructure — no Docker service, no connection pooling, no credentials
- Trivially backed up (copy one file)
- Performant enough for thousands of transactions and years of history
- Portable — the entire database is one file you can inspect in DB Browser for SQLite

SQLite's write-lock limitation only matters at concurrent multi-user scale, which is explicitly out of scope. SQLAlchemy's abstraction layer makes migrating to Postgres a one-line config change if that day ever comes.

**What NOT to use:** PostgreSQL for v1. Adds Docker dependency, connection strings, migration headaches, and zero benefit for this use case.

### Frontend

| Technology | Recommended Version | Purpose | Confidence |
|------------|---------------------|---------|------------|
| React | 18.x | UI framework | HIGH |
| TypeScript | 5.x | Type safety across the frontend | HIGH |
| Vite | 5.x | Build tooling / dev server | HIGH |
| React Router | 6.x | Client-side routing | HIGH |
| TanStack Query (React Query) | 5.x | Server state, API data fetching, caching | HIGH |
| Recharts | 2.x | Charts (spending breakdowns, net worth over time) | MEDIUM |
| Tailwind CSS | 3.x | Utility-first styling | HIGH |

**Why React over Vue/Svelte:**
For a project in active development for months, React's ecosystem depth matters. TanStack Query (the best server-state library available), excellent TypeScript support, and the widest component library selection for financial UI justify it.

**Why TanStack Query:**
Manual fetch + useEffect for an app with file uploads, parsing status, transaction lists, and budget summaries will become a maintenance problem. TanStack Query handles caching, background refetch, loading/error states, and optimistic updates. It is the standard choice for React apps talking to a REST API.

**Why Recharts over Chart.js / D3:**
Recharts is React-native (not a wrapper), responsive by default, and covers all chart types needed: bar charts for budget vs actual, line charts for net worth over time, pie/treemap for spending by category. D3 is a visualisation toolkit requiring significantly more code for standard charts. Chart.js is an imperative DOM-mutating library bolted onto React via refs, which fights React's rendering model.

**What NOT to use:** Next.js for v1. Server-side rendering adds complexity (hydration, server components, deployment model) with zero user-visible benefit for a personal app accessed from one household. Start with Vite + React SPA.

### PDF Parsing — Core Decision

This is the highest-stakes technical decision in the stack.

**Recommendation: pdfplumber as primary, pypdf as fallback for simple text-only formats.**

| Library | Role | Confidence |
|---------|------|------------|
| pdfplumber | Primary: extract transaction tables and text from bank PDFs | HIGH |
| pypdf | Fallback: lightweight text extraction for simple statement formats | HIGH |
| camelot-py | Do not use (see comparison below) | HIGH |
| tabula-py | Do not use (see comparison below) | HIGH |

### Supporting Backend Libraries

| Library | Recommended Version | Purpose | Confidence |
|---------|---------------------|---------|------------|
| python-multipart | 0.0.9+ | File upload handling in FastAPI | HIGH |
| httpx | 0.27+ | Async HTTP client (testing, future integrations) | HIGH |
| pytest | 8.x | Testing | HIGH |
| pytest-asyncio | 0.23+ | Async test support | HIGH |
| python-dateutil | 2.9+ | Date parsing from varied bank statement formats | HIGH |
| decimal (stdlib) | — | Financial arithmetic — never use float for money | HIGH |

**Critical note on money arithmetic:** Never store or compute monetary values as IEEE 754 floats. Use Python's `decimal.Decimal` with explicit precision throughout. Store as INTEGER cents in SQLite (multiply by 100), use Decimal for computation. This is non-negotiable for a finance application.

---

## PDF Parsing: Detailed Comparison

Bank statement PDFs come in two forms:
1. **Text-based PDFs** — generated digitally by the bank; text is selectable. The vast majority of modern bank statements.
2. **Scanned/image PDFs** — a physical statement was scanned. Requires OCR. Rare for digital banks.

For text-based PDFs (the primary case):

### pdfplumber — RECOMMENDED

**What it is:** Built on pdfminer.six. Provides precise character-level coordinate data, word extraction, and `extract_table()` / `extract_tables()` which use bounding-box heuristics to reconstruct tabular data from raw character positions.

**Strengths:**
- Handles PDFs where table lines are not explicitly drawn — columns are visually aligned text, not bordered cells. This is the dominant pattern in bank statements.
- Full control: inspect character positions, bounding boxes, words, lines
- Actively maintained as of August 2025
- Pure Python — no Java, no system library dependencies beyond Python itself
- `extract_table()` has configurable strategies for edge/text-based table detection
- Can crop pages to specific regions before extraction — essential when statements mix header text with transaction tables

**Weaknesses:**
- Requires per-bank format tuning — no magic "read all transactions" function
- Requires writing format-specific parsers per bank

**Confidence:** HIGH

**Version to verify:** 0.11.x (confirm at https://pypi.org/project/pdfplumber/)

---

### pypdf — SECONDARY/FALLBACK

**What it is:** Maintained successor to PyPDF2 (now deprecated). Pure Python PDF reader.

**Strengths:**
- Lightweight and fast
- Good for extracting raw page text when the statement format is simple (one transaction per line, easy delimiter pattern)
- No dependencies beyond Python stdlib

**Weaknesses:**
- `extract_text()` returns a flat string; reconstructing table structure requires manual regex/split parsing
- No coordinate-aware table extraction
- Works well for simple formats, poorly for multi-column or dense tabular layouts

**Best use:** Pre-processing layer (detect bank format from text, check for scanned PDF) before handing to pdfplumber; or as primary for banks with simple line-per-transaction formats.

**Confidence:** HIGH

**Version to verify:** 4.x (confirm at https://pypi.org/project/pypdf/)

---

### camelot-py — DO NOT USE

**Why not:**
- Requires Ghostscript as a system dependency — non-Python install step, heavier Docker images, fragile local setup
- Largely unmaintained as of late 2024; a fork adds OpenCV as a further dependency
- pdfplumber's stream strategy covers the same use case without system dependencies

---

### tabula-py — DO NOT USE

**Why not:**
- Hard Java JVM dependency — requires a JRE installed on the system
- The Python layer is a subprocess wrapper around a Java JAR; errors surface as Java stack traces
- No meaningful advantage over pdfplumber for bank statement formats
- Complex to containerise alongside a Python app

---

### pdfminer.six — DO NOT USE DIRECTLY

pdfplumber wraps pdfminer.six and exposes a far cleaner API. You are already using it transitively via pdfplumber.

---

### OCR path (scanned PDFs)

**Recommendation for v1:** Do not build OCR support. Banks universally generate digital PDFs. Add a check in the parser: if text extraction yields no text, reject the file with a clear error ("This appears to be a scanned PDF — please export a digital statement from your bank's online portal"). Add OCR in a later milestone only if real users report it as a gap.

---

## Recommended Project Structure

```
budget/
├── backend/
│   ├── app/
│   │   ├── api/           # FastAPI route handlers
│   │   ├── parsers/       # One module per bank format
│   │   │   ├── base.py    # Abstract base parser interface
│   │   │   ├── absa.py
│   │   │   ├── fnb.py
│   │   │   └── ...
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic (categorisation, net worth, loan calc)
│   │   └── db.py
│   ├── tests/
│   ├── alembic/
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/         # TanStack Query hooks
│   │   └── api/           # Typed API client
│   ├── package.json
│   └── vite.config.ts
└── .planning/
```

**Parser architecture note:** Each bank gets its own parser module implementing an abstract `BaseParser` with a `parse(pdf_path) -> list[Transaction]` interface. This is the most important structural decision in the codebase — it isolates format-specific heuristics and lets you add banks without touching shared code.

---

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| Language | Python | Node.js/TypeScript | No viable PDF table extraction ecosystem |
| API framework | FastAPI | Django REST Framework | Heavyweight; admin/auth wasted for single-user app |
| API framework | FastAPI | Flask | No async, no validation, more boilerplate |
| Database | SQLite | PostgreSQL | Zero multi-user concurrency need; infrastructure overhead |
| Frontend | React + Vite | Next.js | SSR complexity with no user-visible benefit |
| Frontend | React + Vite | Vue 3 | Smaller ecosystem for financial UI patterns |
| Charts | Recharts | Chart.js | Imperative; fights React rendering model |
| Charts | Recharts | D3 | Too low-level for standard financial charts |
| PDF primary | pdfplumber | camelot-py | Ghostscript system dependency, maintenance concerns |
| PDF primary | pdfplumber | tabula-py | Java JVM dependency, subprocess architecture |
| PDF primary | pdfplumber | pdfminer.six | pdfplumber wraps it with a better API |

---

## Installation

```bash
# Backend (Python 3.12+)
pip install fastapi "uvicorn[standard]" sqlalchemy alembic "pydantic[email]" \
            python-multipart httpx python-dateutil

# PDF parsing
pip install pdfplumber pypdf

# Dev / testing
pip install pytest pytest-asyncio

# Frontend
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install react-router-dom @tanstack/react-query recharts
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

---

## Version Verification Required

Web access was unavailable during this research session. Verify these versions against official sources before starting implementation.

| Package | Stated Version | Verify At |
|---------|---------------|-----------|
| pdfplumber | 0.11.x | https://pypi.org/project/pdfplumber/ |
| pypdf | 4.x | https://pypi.org/project/pypdf/ |
| fastapi | 0.111+ | https://pypi.org/project/fastapi/ |
| sqlalchemy | 2.0+ | https://pypi.org/project/SQLAlchemy/ |
| pydantic | 2.x | https://pypi.org/project/pydantic/ |
| react | 18.x | https://www.npmjs.com/package/react |
| @tanstack/react-query | 5.x | https://www.npmjs.com/package/@tanstack/react-query |
| recharts | 2.x | https://www.npmjs.com/package/recharts |

---

## Confidence Summary

| Area | Confidence | Basis |
|------|------------|-------|
| Python as language | HIGH | Unambiguous: no equivalent PDF ecosystem in any other language |
| FastAPI as framework | HIGH | Stable, widely adopted, appropriate for this scope |
| SQLite for v1 | HIGH | Architectural reasoning independent of version |
| React + Vite + TypeScript | HIGH | Industry-standard SPA stack, stable |
| TanStack Query | HIGH | De-facto standard for React server state |
| pdfplumber as primary parser | HIGH | Established pattern, actively maintained |
| Recharts | MEDIUM | Good fit; verify it remains maintained vs alternatives (visx, nivo) |
| Specific library versions | LOW | Web access unavailable; verify all before use |
| camelot/tabula: do not use | HIGH | Dependency-based reasoning, not version-dependent |
