# ME009 — Security Report, Phase 2

Scope: database layer and migrations only (no API/authentication code exists yet).
All checks were run in an isolated environment (PostgreSQL 16.16, Linux). Nothing was run on the owner's `me009`.

## Checks performed (actual results)
| Check | Result |
|---|---|
| `bandit -r app migrations` (4003 LOC) | 0 issues (low/medium/high all 0) |
| `pip-audit -r requirements.txt` | No known vulnerabilities |
| Secrets in repository | none; `.env` is git-ignored, `.env.example` has empty values |
| SQL built with f-strings in migrations | reviewed: only constant tuples defined in the migration file, no external input |
| Real data in tests | none; all rows are synthetic (`SYNTH-*`, `synthetic-*`) |

## Controls added in Phase 2
1. **Credential storage**: `auth.users.password_hash` must look like a PHC string (CHECK), no plaintext column exists
   (unit test forbids `password`, `secret`, `token`, `api_key` column names). Refresh tokens store only a SHA-256
   hash (CHECK `^[0-9a-f]{64}$`) with a rotation `family_id` for reuse detection.
2. **Account hygiene data**: lock-out fields, `is_active`, forced password change flag; users are never deleted (`RESTRICT`).
3. **Immutable audit trail**: UPDATE/DELETE/TRUNCATE on `audit.events` and `audit.human_oversight_events` are rejected by
   triggers; purge is a deliberate DBA action. Human actions can be tied to a user (`actor_user_id`).
4. **Integrity constraints**: exact `NUMERIC` money/quantities, plausibility CHECKs, enums instead of free text for states.
5. **Migration safety**: guard refuses non-`*_test` databases without explicit confirmation; tests refuse non-`*_test` databases.
6. **Data minimisation**: no names, national IDs, phone numbers or IP addresses are stored by the new tables.

## Findings and residual risks
| ID | Severity (for production) | Finding | Recommendation |
|---|---|---|---|
| F-1 | High | The application connects as superuser `postgres` in development. A superuser can disable the audit triggers. | Phase 5: separate owner/migration role and a restricted application role (no DDL, no TRIGGER, no TRUNCATE; credentials table readable only by the auth service). |
| F-2 | High | No encryption at rest and no TLS enforcement for the DB connection. JSONB/text fields (`context`, `audit_metadata`, `raw_text`, `image_reference`) may contain patient data. | Disk/volume encryption, `sslmode=verify-full`, and a PHI-scrubbing layer before logging/audit writes (Phase 3). |
| F-3 | Medium | Authentication is structure only: no hashing code, no lock-out logic, no token issuance yet. | Phase 3 with argon2id, constant-time compare, generic error messages, rate limit on login. |
| F-4 | Medium | No row-level security / tenancy (O-5). Any authorised user would see all cases. | Decide tenancy model; enforce in service layer and, if multi-site, with RLS. |
| F-5 | Medium | Retention/deletion policy is undefined and conflicts with immutable audit rows (O-9). | Legal review; documented purge procedure with its own audit record. |
| F-6 | Low | `updated_at` is maintained by the ORM only (O-7). Raw SQL updates will not change it. | Optional DB trigger. |
| F-7 | Low | CI workflow was never executed (no GitHub access); only YAML syntax was validated. | First PR run is the real verification. |
| F-8 | Info | Not tested on Windows or against the owner's PostgreSQL installation. | Run the commands in README on Windows and report results. |

## Not assessed
Penetration testing, threat modelling of the future API, legal/regulatory compliance (no compliance is claimed).
