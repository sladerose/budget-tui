# Phase 01: Foundation and Data Model - Context

**Gathered:** 2026-04-01
**Status:** Ready for planning

<domain>
## Phase Boundary

The project scaffold, database schema, and all foundational correctness constraints are established — integer-cent money storage, deduplication key design, import audit trail, and account snapshot support — before any feature code is written.

</domain>

<decisions>
## Implementation Decisions

### Project Structure
- **D-01:** Layered Architecture — Separate directories for routes, domain services, and repository layers for maximum testability.
- **D-02:** Mono-repo Style — `/backend` for Python and `/frontend` for React at the project root.
- **D-03:** Nested in `/backend` — Alembic migrations and configuration for the backend will be placed inside the `/backend` directory.
- **D-04:** Pydantic Settings — Type-safe configuration with `.env` support and validation for environment variables and settings.

### Database Schema Details
- **D-05:** snake_case + UUID PKs — Use `snake_case` for table names and UUID primary keys for future-proofing and robustness.
- **D-06:** Global Timestamps — Include `created_at` and `updated_at` on all database tables for auditing and debugging.
- **D-07:** Soft Deletes Enabled — Use `deleted_at` flags on critical tables to allow for data recovery.
- **D-08:** Original PDF Fields — Store `original_description` and `original_amount` on each transaction row to ensure data re-verification and parsing fixes.

### API Access & Security
- **D-09:** Header-based API Key — Use a simple `X-API-KEY` header for household access security.
- **D-10:** Restricted (localhost:5173) — Implement a CORS policy that only allows requests from the Vite frontend.
- **D-11:** Simple Header-only Access — The frontend will send the API key in every request, with no server-side session state needed.

### Data Validation & Money Types
- **D-12:** Strict Pydantic Models — Strictly validate all incoming data for accuracy at the API boundary.
- **D-13:** API Layer Conversion — Pydantic models will handle the conversion of input money values to integer cents at the API boundary.
- **D-14:** Integer Cents Only — The API will only return monetary values as integer cents; the frontend is responsible for all formatting.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Core References
- `.planning/PROJECT.md` — Project core value and evolution rules
- `.planning/ROADMAP.md` — Phase goals and success criteria
- `.planning/REQUIREMENTS.md` — Full v1 requirement list
- `.planning/research/SUMMARY.md` — Technical research findings
- `.planning/research/STACK.md` — Recommended technology stack and rationale

### Architectural Standards
- `.planning/research/ARCHITECTURE.md` — Layered architecture patterns and component boundaries
- `.planning/research/PITFALLS.md` — Critical pitfalls to avoid (money arithmetic, deduplication)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- None — Project starting from scratch.

### Established Patterns
- None — This phase establishes the first patterns for the project.

### Integration Points
- `/backend` — Entry point for the FastAPI application.
- `/frontend` — Entry point for the React + Vite application (Phase 2+).

</code_context>

<specifics>
## Specific Ideas

- Ensure SQLite is configured for WAL mode for better concurrency if accessed from multiple processes (e.g., dev and DB browser).
- Use a single source of truth for the API key in development (e.g., in `.env`).

</specifics>

<deferred>
## Deferred Ideas

- None — All discussed decisions were focused on the foundational setup.

</deferred>

---

*Phase: 01-foundation-and-data-model*
*Context gathered: 2026-04-01*
