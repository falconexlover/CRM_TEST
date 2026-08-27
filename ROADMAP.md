# CRM_TEST roadmap

Last reviewed: 2026-08-27

## Product direction

The repository is a FastAPI mini-CRM that registers leads and interactions, assigns available operators by source-specific weight, and exposes distribution analytics. It is currently a test-task prototype, not a production CRM.

## Priorities

1. **Reliability baseline** — add tests for weighted assignment, capacity limits, repeat leads, closing interactions, unassigned work, and analytics; run them in CI.
2. **Consistent allocation** — define and implement transaction/concurrency behavior so simultaneous requests cannot silently overrun operator capacity.
3. **Data contract** — validate positive limits and weights, enforce the source/operator configuration invariant, and document API error behavior.
4. **Schema lifecycle** — replace startup table creation and the SQLite-specific manual schema patch with versioned migrations and environment-based database configuration.
5. **Operational workflow** — decide how unassigned interactions are queued, retried, or assigned manually, with an auditable close/reopen lifecycle.
6. **Production gate, if adopted** — authentication, authorization, audit logging, observability, backup/restore, deployment, and load acceptance are required before production use.

## Explicit non-goals

- The current roadmap does not claim production readiness.
- PostgreSQL, a web UI, and external channel integrations require a product decision before implementation.
