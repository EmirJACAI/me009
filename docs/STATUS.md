# ME009 — Status

_Last updated: end of Phase 2 (branch `claude/phase-2`)._

## Product mission (authoritative)
Smart Pharmacist Assistant with an independent Final Safety Gate. A decision-support system: it never
replaces the physician or pharmacist, never issues prescriptions, and escalates high-risk, incomplete or
conflicting cases to a human. (It is **not** a plain pharmacy-management system.)

## What exists and is verified
| Area | State |
|---|---|
| Database | 11 schemas, 50 tables, 62 foreign keys (all `RESTRICT`), 17 enum types |
| Migrations | 8 linear revisions (`1a15e51c02d0` … `p2f_audit_append_only`), each reversible and tested |
| Auth data model | `auth` schema (6 tables) — **structure only**, no login/JWT code yet |
| Audit | append-only triggers on both audit tables |
| API | `/health`, `/health/db` only |
| Tests | 65 (34 without a database + 31 PostgreSQL integration tests) |

## Not implemented yet (do not treat as available)
Authentication endpoints/JWT/RBAC enforcement, repositories/services, `/api/v1/*`, prescription engine/OCR,
medication normalisation, safety rules and Final Safety Gate, evidence engine, specialist registry/orchestrator,
Docker, seed data (no drug data, no 416 specialist profiles, no roles/permissions).

## Main database `me009`
Verified by the owner to be empty (no project schemas, no `alembic_version`). **No migration has been run on it.**
Run order and exact commands: README → "Migration".

## Needs owner decisions
- D-003 (case confidence default 0.0) — see `docs/DECISIONS.md`.
- O-6 RBAC matrix, O-1 age unit, O-4 prescription source semantics.
- Phase 4 inputs: a licensed/official drug-data source and the 416 specialist profile file.

## Next
Phase 3: repositories/services, Pydantic schemas, `/api/v1`, JWT + RBAC on the `auth` schema, error model,
pagination, audit logging, safe upload handling, API tests.
