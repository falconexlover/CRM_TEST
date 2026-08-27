# CRM_TEST status

Last updated: 2026-08-27

## Current state

- FastAPI endpoints exist for operators, sources, source weights, interactions, leads, closing interactions, and distribution analytics.
- Persistence uses a local SQLite database through SQLAlchemy.
- Interactions may be stored without an operator when no configured operator is eligible.
- No repository test suite or CI workflow is present.
- Schema initialization is performed at application startup, including a manual SQLite column check.

## Readiness

| Area | State | Evidence / next gate |
|---|---|---|
| Prototype API | Implemented | Routes and service layer are present |
| Automated verification | Missing | Complete the reliability baseline plan |
| Concurrent allocation | Unverified | Define invariants and add concurrency tests |
| Production operations | Not ready | Auth, migrations, observability, recovery, and deployment acceptance are absent |

## Active plan

See `docs/plans/active/reliability-baseline.md`.
