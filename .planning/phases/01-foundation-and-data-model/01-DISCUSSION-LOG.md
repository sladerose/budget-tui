# Phase 01: Foundation and Data Model - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-01
**Phase:** 01-foundation-and-data-model
**Areas discussed:** Project Structure, Database Schema Details, API Access & Security, Data Validation & Money Types

---

## Project Structure

| Option | Description | Selected |
|--------|-------------|----------|
| Layered Architecture | Separate routes, domain services, and repository layers. | ✓ |
| Flat Layout | Simple layout with a few core files. | |
| Vertical Slice | Organize by feature (accounts, transactions). | |

| Option | Description | Selected |
|--------|-------------|----------|
| Mono-repo Style | Separate /backend and /frontend folders. | ✓ |
| Nested Frontend | Keep backend at root, add /frontend later. | |

| Option | Description | Selected |
|--------|-------------|----------|
| Nested in /backend | Inside the /backend directory for a self-contained setup. | ✓ |
| Root-level alembic/ | Standard alembic/ folder at the project root. | |

| Option | Description | Selected |
|--------|-------------|----------|
| Pydantic Settings | Type-safe config and validation. | ✓ |
| Standard os.environ | Simple environment variable access. | |

---

## Database Schema Details

| Option | Description | Selected |
|--------|-------------|----------|
| snake_case + Integer PKs | Simple Integer primary keys. | |
| snake_case + UUID PKs | UUID primary keys for future-proofing and robustness. | ✓ |

| Option | Description | Selected |
|--------|-------------|----------|
| Global Timestamps | Include created_at and updated_at on all tables. | ✓ |
| Targeted Timestamps | Only add to critical tables. | |

| Option | Description | Selected |
|--------|-------------|----------|
| Soft Deletes Enabled | Use deleted_at flags to allow data recovery. | ✓ |
| Hard Deletes Only | Permanent deletion for all records. | |

| Option | Description | Selected |
|--------|-------------|----------|
| Original PDF Fields | Store raw description and amount for re-verification. | ✓ |
| Normalized Only | Only store normalized fields. | |

---

## API Access & Security

| Option | Description | Selected |
|--------|-------------|----------|
| Header-based API Key | Simple X-API-KEY header for authentication. | ✓ |
| Local-only (No Auth) | Only allow requests from localhost. | |
| Full OAuth2/OpenID | Complete OAuth2 setup with separate user accounts. | |

| Option | Description | Selected |
|--------|-------------|----------|
| Restricted (localhost:5173) | Only allow Vite frontend access. | ✓ |
| Open to All | Allow any domain to access the API. | |

| Option | Description | Selected |
|--------|-------------|----------|
| Simple Header-only Access | Frontend sends API key in every request. | ✓ |
| JWT with API Key Login | Use API key to "login" and get a JWT. | |

---

## Data Validation & Money Types

| Option | Description | Selected |
|--------|-------------|----------|
| Strict Pydantic Models | Strictly validate all incoming data. | ✓ |
| Relaxed Pydantic Coercion | Attempt to coerce types where possible. | |

| Option | Description | Selected |
|--------|-------------|----------|
| API Layer Conversion | Handle money conversion at the API boundary. | ✓ |
| Domain Layer Conversion | Handle conversion in the business logic. | |

| Option | Description | Selected |
|--------|-------------|----------|
| Integer Cents Only | API only returns integer cents for efficiency. | ✓ |
| Both Cents and String | Return both cents and pre-formatted strings. | |

---

## Claude's Discretion

- Choice of specific FastAPI dependencies (e.g., `uvicorn`, `python-multipart`).
- Implementation details for the UUID generation pattern.
- Configuration of Pydantic validators.

## Deferred Ideas

- None.
