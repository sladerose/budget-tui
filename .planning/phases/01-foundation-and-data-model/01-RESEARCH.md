# Phase 1: Foundation and Data Model - Research

**Researched:** 2026-04-01
**Domain:** FastAPI, SQLAlchemy 2.0, Alembic, React 19, Vite 8, SQLite WAL
**Confidence:** HIGH

## Summary

This phase establishes the bedrock of the Household Budget Platform. We are building a high-performance, type-safe foundation using the latest 2026-era stack. The backend is powered by FastAPI 0.135+ and SQLAlchemy 2.0+, using Python 3.14's latest features. The frontend uses React 19 and Vite 8 (Rolldown-based) for near-instant builds. Data integrity is enforced at the database level with UUIDs, strict schemas, and integer-cent money storage.

**Primary recommendation:** Use `uv` for lightning-fast backend dependency management and implement the SQLAlchemy 2.0 `Mapped` pattern with automatic `snake_case` naming and a global soft-delete filter to ensure a robust, future-proof data model.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **Project Structure:** Mono-repo style with `/backend` (FastAPI + Alembic) and `/frontend` (React + Vite).
- **Layered Architecture:** Separate directories for `api`, `services`, `repository`, `models`, and `schemas`.
- **Database Schema:** 
    - UUID primary keys (snake_case).
    - Global timestamps (`created_at`, `updated_at`) on all tables.
    - Soft deletes (`deleted_at`) on critical tables.
    - Original PDF fields on transactions (`original_description`, `original_amount`).
- **Security:** Simple header-based `X-API-KEY` access.
- **CORS:** Restricted to `localhost:5173`.
- **Money Types:** Strict integer cents in the database and API; Pydantic handles conversion at the boundary.

### the agent's Discretion
- **Deduplication Strategy:** Design a stable hash for bank transactions to prevent duplicates.
- **SQLite Configuration:** Enable WAL (Write-Ahead Logging) mode for better dev/runtime concurrency.
- **Dependency Management:** Use of modern tools like `uv`.

### Deferred Ideas (OUT OF SCOPE)
- None — Phase 1 focus is purely on infrastructure.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| REQ-01 | SQLite Schema with all tables (accounts, transactions, etc.) | Standard SQLAlchemy 2.0 patterns for UUIDs and mixins. |
| REQ-02 | Alembic migrations produce full schema from scratch | Alembic 1.18+ configuration and naming convention support. |
| REQ-03 | Monetary columns use INTEGER cents | Pydantic v2 validators for money-to-cents conversion. |
| REQ-04 | Unique constraints for deduplication hashes | Hash generation strategy using Date, Amount, Description, and Account. |
| REQ-05 | FastAPI health-check wired to DB | FastAPI 0.135+ router setup and database session injection. |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | 3.14.3 | Runtime | Latest stable; high performance; free-threading support. |
| FastAPI | 0.135.1 | API Framework | Async native, Pydantic v2 integration, automatic OpenAPI. |
| SQLAlchemy | 2.0.48 | ORM | Type-safe `Mapped` columns, backend-agnostic UUIDs. |
| Alembic | 1.18.4 | Migrations | Industry standard for Python DB migrations. |
| Pydantic | 2.12.5 | Validation | Fast Rust-based validation, strict typing. |
| Vite | 8.0.3 | Frontend Build | Uses Rolldown (Rust) for 10-30x faster builds than Vite 5. |
| React | 19.2.4 | UI Framework | Stable Server Components and hardened Actions support. |
| SQLite | 3.52.0 | Database | Zero-infra, WAL mode support, portable. |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| uv | 0.11.2 | Package Manager | Use for all backend dependency management (replaces pip/poetry). |
| Tailwind CSS | 4.2.2 | Styling | Rust-based engine; CSS-first configuration. |
| TanStack Query | 5.96.1 | Data Fetching | Standard for React server state management. |
| python-multipart | 0.0.9+ | File Uploads | Required for PDF upload handling in FastAPI. |
| pytest-asyncio | 0.23+ | Testing | Required for testing async FastAPI routes. |

**Installation:**
```bash
# Backend (using uv)
uv init backend
cd backend
uv add fastapi sqlalchemy alembic pydantic-settings uvicorn python-multipart
uv add --dev pytest pytest-asyncio httpx

# Frontend (using npm)
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install @tanstack/react-query axios lucide-react
npm install -D tailwindcss @tailwindcss/vite
```

## Architecture Patterns

### Recommended Project Structure
```
/
├── backend/
│   ├── alembic/            # Migrations
│   ├── app/
│   │   ├── api/            # Routes & Dependencies
│   │   ├── core/           # Config (Pydantic Settings)
│   │   ├── db/             # Session & Base
│   │   ├── models/         # SQLAlchemy Models
│   │   ├── repository/     # CRUD Logic
│   │   ├── schemas/        # Pydantic Schemas
│   │   ├── services/       # Business Logic
│   │   └── main.py         # Entry point
│   ├── tests/              # Pytest suite
│   ├── alembic.ini
│   └── pyproject.toml
└── frontend/
    ├── src/
    │   ├── api/            # React Query hooks
    │   ├── components/
    │   ├── hooks/
    │   ├── pages/
    │   └── App.tsx
    ├── index.html
    └── package.json
```

### Pattern 1: SQLite WAL Mode
**What:** Write-Ahead Logging allows readers to not block writers and vice versa.
**When to use:** Essential for development if using a DB Browser alongside the running app.
**Example:**
```python
# Source: SQLAlchemy Official Docs / StackOverflow
from sqlalchemy import event
from sqlalchemy.engine import Engine

@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()
```

### Pattern 2: Global Soft Delete Filter
**What:** Automatically filter out records where `deleted_at` is not null.
**When to use:** For all models inheriting from `SoftDeleteMixin`.
**Example:**
```python
@event.listens_for(Session, "do_orm_execute")
def _add_soft_delete_filter(execute_state):
    if (execute_state.is_select and 
        not execute_state.execution_options.get("include_deleted", False)):
        execute_state.statement = execute_state.statement.options(
            with_loader_criteria(
                SoftDeleteMixin,
                lambda cls: cls.deleted_at == None,
                include_subclasses=True,
            )
        )
```

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Money Arithmetic | Float/Double | `INTEGER` cents | Prevents rounding errors ($10.50 -> 1050). |
| Table Naming | Manual `__tablename__` | `declared_attr.directive` | Ensures consistent snake_case across all models. |
| Primary Keys | Auto-increment Ints | `UUID` (v4) | Safer for merging data, prevents ID enumeration. |
| Auth logic | Custom Session/JWT | Header `X-API-KEY` | Simple household access requirement (D-09). |

## Common Pitfalls

### Pitfall 1: SQLite Locking
**What goes wrong:** "Database is locked" errors when multiple processes (app + migrations + DB Browser) touch the file.
**Why it happens:** Default DELETE journal mode locks the entire DB during writes.
**How to avoid:** Enable **WAL mode** (see Pattern 1) and use `PRAGMA synchronous=NORMAL`.

### Pitfall 2: Floating Point Drift
**What goes wrong:** Total balances don't sum correctly ($0.1 + $0.2 != $0.3).
**Why it happens:** IEEE 754 floats cannot represent some decimal fractions exactly.
**How to avoid:** Store money as **Integer cents**. Convert at the API boundary using Pydantic.

### Pitfall 3: Deduplication Hash Collisions
**What goes wrong:** Legitimate transactions on the same day with the same amount get skipped.
**Why it happens:** Hash only includes Date and Amount.
**How to avoid:** Hash MUST include `Date | Amount | Description | AccountID`.

## Code Examples

### SQLAlchemy Base with UUIDs and snake_case
```python
import re
from uuid import UUID, uuid4
from sqlalchemy.orm import DeclarativeBase, declared_attr, mapped_column
from sqlalchemy.types import Uuid

class Base(DeclarativeBase):
    @declared_attr.directive
    def __tablename__(cls) -> str:
        return re.sub(r'(?<!^)(?=[A-Z])', '_', cls.__name__).lower()

# Annotated type for easy reuse
uuid_pk = Annotated[UUID, mapped_column(Uuid, primary_key=True, default=uuid4)]
```

### Pydantic Money to Cents Validator
```python
from pydantic import BaseModel, field_validator

class TransactionCreate(BaseModel):
    amount_decimal: float  # Input from UI/PDF as float or Decimal
    
    @field_validator("amount_decimal", mode="after")
    @classmethod
    def convert_to_cents(cls, v: float) -> int:
        return int(round(v * 100))
```

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | Backend Runtime | ✓ | 3.14.3 | — |
| Node.js | Frontend Build | ✓ | 25.2.1 | — |
| NPM | Package Management | ✓ | 11.6.2 | — |
| SQLite | Datastore | ✓ | 3.52.0 | — |
| uv | Backend Management | ✓ | 0.11.2 | use pip (slower) |

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | Pytest 8.x + pytest-asyncio |
| Config file | `backend/pyproject.toml` |
| Quick run command | `pytest` |
| Full suite command | `pytest --cov=app tests/` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| REQ-01 | DB Schema exists | integration | `pytest tests/test_db.py` | ❌ Wave 0 |
| REQ-02 | Migrations up-to-date | smoke | `alembic check` | ❌ Wave 0 |
| REQ-05 | Health check returns 200 | smoke | `pytest tests/test_main.py` | ❌ Wave 0 |

## Sources

### Primary (HIGH confidence)
- **SQLAlchemy 2.0 Docs** - Mapped columns and event listeners for SQLite WAL.
- **FastAPI Official Docs** - Directory structure and dependency injection patterns.
- **Vite/Tailwind Official** - New Vite 8 and Tailwind v4 architecture updates.

### Secondary (MEDIUM confidence)
- **Community Patterns** - Best practices for transaction deduplication hashing.

## Metadata
**Confidence breakdown:**
- Standard stack: HIGH - Verified latest 2026 versions.
- Architecture: HIGH - Follows established Repository-Service pattern.
- Pitfalls: HIGH - Common SQLite and financial software issues addressed.

**Research date:** 2026-04-01
**Valid until:** 2026-05-01 (Stable stack, but move fast)
