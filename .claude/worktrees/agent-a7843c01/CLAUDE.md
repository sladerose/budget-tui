<!-- GSD:project-start source:PROJECT.md -->
## Project

**Household Budget Platform**

A personal budgeting platform for a couple managing pooled household finances. It ingests PDF bank statements from multiple accounts, automatically parses and categorises transactions, and surfaces spending insights, budget tracking, and net worth over time — replacing a manual spreadsheet.

**Core Value:** Upload our PDF statements and immediately know where our money went, whether we're on track, and what we actually own — with zero manual data entry.

### Constraints

- **Data format**: PDF bank statements only (for now) — no live API access; PDF parsing must handle varied bank formats
- **Scope**: v1 replaces the spreadsheet — don't over-engineer; get the core loop working first
<!-- GSD:project-end -->

<!-- GSD:stack-start source:research/STACK.md -->
## Technology Stack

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
- Django brings ORM, admin, auth, and session management — all of which you either don't need (no multi-user auth for a personal household app) or will replace anyway. Heavyweight for a JSON API.
- Flask has no async support, no built-in validation, and requires stitching together more packages.
- FastAPI gives you async, automatic OpenAPI docs, Pydantic validation, and a lean surface area. For a personal project where you own both ends (API + frontend), this is the right fit.
### Database
| Technology | Recommended Version | Purpose | Confidence |
|------------|---------------------|---------|------------|
| SQLite | 3.45+ (bundled with Python 3.12) | Primary datastore | HIGH |
| SQLAlchemy | 2.0+ | ORM layer over SQLite (or Postgres if you scale) | HIGH |
- Zero infrastructure — no Docker service, no connection pooling, no credentials
- Trivially backed up (copy one file)
- Performant enough for thousands of transactions and years of history
- Portable — the entire database is one file you can inspect in DB Browser for SQLite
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
### PDF Parsing — Core Decision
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
## PDF Parsing: Detailed Comparison
### pdfplumber — RECOMMENDED
- Handles PDFs where table lines are not explicitly drawn — columns are visually aligned text, not bordered cells. This is the dominant pattern in bank statements.
- Full control: inspect character positions, bounding boxes, words, lines
- Actively maintained as of August 2025
- Pure Python — no Java, no system library dependencies beyond Python itself
- `extract_table()` has configurable strategies for edge/text-based table detection
- Can crop pages to specific regions before extraction — essential when statements mix header text with transaction tables
- Requires per-bank format tuning — no magic "read all transactions" function
- Requires writing format-specific parsers per bank
### pypdf — SECONDARY/FALLBACK
- Lightweight and fast
- Good for extracting raw page text when the statement format is simple (one transaction per line, easy delimiter pattern)
- No dependencies beyond Python stdlib
- `extract_text()` returns a flat string; reconstructing table structure requires manual regex/split parsing
- No coordinate-aware table extraction
- Works well for simple formats, poorly for multi-column or dense tabular layouts
### camelot-py — DO NOT USE
- Requires Ghostscript as a system dependency — non-Python install step, heavier Docker images, fragile local setup
- Largely unmaintained as of late 2024; a fork adds OpenCV as a further dependency
- pdfplumber's stream strategy covers the same use case without system dependencies
### tabula-py — DO NOT USE
- Hard Java JVM dependency — requires a JRE installed on the system
- The Python layer is a subprocess wrapper around a Java JAR; errors surface as Java stack traces
- No meaningful advantage over pdfplumber for bank statement formats
- Complex to containerise alongside a Python app
### pdfminer.six — DO NOT USE DIRECTLY
### OCR path (scanned PDFs)
## Recommended Project Structure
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
## Installation
# Backend (Python 3.12+)
# PDF parsing
# Dev / testing
# Frontend
## Version Verification Required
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
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

Conventions not yet established. Will populate as patterns emerge during development.
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

Architecture not yet mapped. Follow existing patterns found in the codebase.
<!-- GSD:architecture-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd:quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd:debug` for investigation and bug fixing
- `/gsd:execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd:profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
