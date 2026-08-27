# Reliability baseline

Status: proposed

Owner: unassigned
Updated: 2026-08-27

## Goal

Turn the existing mini-CRM prototype into a reproducibly verified service without expanding its product scope.

## Deliverables

- Tests for operator eligibility, load limits, weighted selection, repeat lead identity, close behavior, unassigned interactions, and analytics.
- A CI job that installs declared dependencies and runs the tests in a clean environment.
- Written allocation invariants and a concurrency test demonstrating that capacity cannot be exceeded.
- A migration decision covering SQLite development and any future production database.

## Acceptance

- The full test suite passes from a clean checkout in CI.
- Simultaneous interaction creation cannot leave an operator above its configured open-interaction limit.
- Database schema changes are versioned and repeatable.
- `STATUS.md` records the verified result and remaining production blockers.
