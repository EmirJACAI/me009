# ME009 — Technical Decisions

Format: ID, status, decision, reason, reversibility. Status values:
**Accepted** (within the approved Phase 2 scope), **Needs approval** (reversible, but
product/safety relevant: please confirm), **Open** (not decided, recorded only).

## Phase 2 (branch `claude/phase-2`)

### D-001 Six small, independently reversible revisions on top of `7f5551010cd2` — Accepted
The two applied-or-appliable revisions are not edited (except the Phase 1 `downgrade` fix).
Phase 2 adds `2a`…`2f` (defaults, types/checks, indexes, enums, auth, audit triggers).
Reason: each step can be reviewed, upgraded and downgraded alone; tests walk every step.

### D-002 Server defaults — Accepted
`id` → `gen_random_uuid()` (core in PostgreSQL 13+, no extension), `created_at`/`updated_at` → `now()`,
state defaults mirror the ORM defaults. Python-side defaults stay.
Reason: raw SQL, migrations and future workers must behave like the ORM.
Deferred: DB-level `updated_at` trigger (see O-7); `updated_at` is maintained by the ORM only.

### D-003 `core.cases.current_confidence` default 1.0 → 0.0 — Needs approval
A new, unassessed case must not claim full confidence. 0.0 means "not assessed yet".
Reversible: change the default back (ORM + `ALTER COLUMN SET DEFAULT`).

### D-004 `pharmacy.prices.currency`: no default, ISO-4217 shape check — Accepted
The previous default `'USD'` was a silent guess. The currency must be explicit; CHECK `^[A-Z]{3}$`.

### D-005 Numeric policy — Accepted
Money `NUMERIC(18,4)`; stock/prescribed quantity `NUMERIC(14,3)`; patient weight `NUMERIC(6,2)`;
lab/vital numeric values unconstrained `NUMERIC` (units/precision vary by test);
temperature `NUMERIC(6,2)`; humidity `NUMERIC(5,2)`.
`FLOAT` remains **only** for confidence scores (0..1, already range-checked).
Reason: exact decimal arithmetic for money, stock and thresholds; no binary rounding surprises.
Reversible: columns convert back to `double precision` (precision loss only beyond float limits).

### D-006 Calendar dates are `DATE` — Accepted
`pharmacy.batches.expiry_date`, `evidence.sources.publication_date`, `clinical.symptoms.onset_date`
(were `timestamptz`). Conversion uses the UTC calendar date; downgrade restores midnight UTC.
All other timestamps stay `timestamptz` (already so).

### D-007 Plausibility CHECK constraints — Accepted
Integrity bounds, **not clinical rules**: age 0–150, weight 0–700 kg, quantity > 0, line/version numbers ≥ 1,
temperature ≥ −273.15 °C, humidity 0–100 %. Rejects corrupt/garbage input at the database level.

### D-008 Enums and statuses — Accepted (value sets provisional)
1. Duplicate PostgreSQL enum types that mirror one Python enum are merged:
   `safety.risk_level`, `specialist.risk_level` → `core.risk_level`;
   `prescription.source_type` → `core.source_type`; `specialist.escalation_type` → `safety.escalation_type`.
2. Free-text state columns become enums: `prescription.ocr_status` (PENDING, PROCESSING, COMPLETED, FAILED),
   `prescription.verification_status` (UNVERIFIED, NEEDS_REVIEW, VERIFIED, REJECTED),
   `prescription.item_status` (EXTRACTED, NEEDS_REVIEW, CONFIRMED, CORRECTED, REJECTED),
   `routing.graph_status` (PENDING, RUNNING, COMPLETED, PARTIAL, FAILED, BLOCKED, CANCELLED).
   Values can be extended later with `ALTER TYPE … ADD VALUE`; Phase 4 may refine them.
3. Clinical descriptors (`allergies.severity`, `symptoms.severity`, `conditions.status`) stay text:
   inventing a medical vocabulary is forbidden; they will be coded when a terminology source is chosen.
4. Nullability is not changed except where a column was already NOT NULL (no data rewrite).
Conversion uses `UPPER(value)::enum`; non-matching legacy values make the migration fail loudly
(PostgreSQL DDL is transactional, nothing is half-applied). Pre-check queries are in the revision docstring.

### D-009 Indexes — Accepted
Add 5 missing FK indexes. Drop 6 redundant unique *indexes* that duplicate a UNIQUE constraint
(`cases.case_number`, `patient_contexts.case_id`, `active_ingredients.name|normalized_name`,
`triggers.code`, `specialists.code`): double write cost, no benefit. The UNIQUE constraints remain.

### D-010 Authentication data model — Accepted (new schema `auth`)
Tables: `users`, `roles`, `permissions`, `role_permissions`, `user_roles`, `refresh_tokens`.
- Separate schema → separate grants for credential data (least privilege, later Phase 5).
- `users.password_hash` holds a self-describing PHC string; the algorithm is chosen in Phase 3
  (recommendation: argon2id). No plaintext, no reversible encryption.
- `username`/`email`/role and permission codes are stored lower-case (CHECK) → plain UNIQUE works.
- Lockout fields (`failed_login_attempts`, `locked_until`) and `is_active`; users are deactivated, never deleted
  (all FKs `RESTRICT`) so the audit trail stays valid.
- `refresh_tokens` stores only a SHA-256 hash, with `family_id` for rotation/reuse detection.
- No role/permission seed data in migrations (see O-6); only structure.
- Not stored (data minimisation): no IP address, no national ID, no phone number.

### D-011 Traceability links — Accepted
Nullable FKs: `audit.events.actor_user_id`, `audit.human_oversight_events.actor_user_id`,
`core.cases.created_by_user_id`. The text column `actor` stays (system/AI actors such as `system:safety_gate`).
Nullable because rows may pre-exist; the service layer (Phase 3) will require it for human actions.

### D-012 Audit tables are append-only — Accepted
Row triggers reject UPDATE/DELETE and a statement trigger rejects TRUNCATE on `audit.events` and
`audit.human_oversight_events`. A retention purge is a deliberate, logged DBA action
(`ALTER TABLE … DISABLE TRIGGER`), never an application operation.

### D-013 Test expectations changed — Accepted
Totals are now 11 schemas / 50 tables / 62 FKs (44 + 6 new tables). A new regression test asserts that all
original 44 tables and 10 schemas still exist, so nothing can be silently dropped.

### D-014 CI — Accepted
`.github/workflows/ci.yml`: PostgreSQL 16 service, `pytest`. It is the neutral referee for both reviewers.
Not executed locally (no GitHub access in the author environment); the YAML is syntax-checked only.

## Open questions / deferred (no decision taken)
- **O-1** `clinical.patient_contexts.age` is an integer without unit; paediatric dosing needs months/days or a birth date.
- **O-2** Uniqueness of `pharmacy.inventory` and `pharmacy.prices` rows (snapshot vs ledger) is undefined; no constraint added.
- **O-3** Missing per spec: manufacture date on batches, insurance data.
- **O-4** `prescription.prescriptions.source` uses `SourceType` (USER/OCR/…); the spec talks about input format (image/PDF/structured/text).
- **O-5** Multi-pharmacy tenancy (user ↔ location scoping) is not modelled; assumption: single organisation per deployment.
- **O-6** RBAC matrix needs approval. Proposal: roles `pharmacist`, `senior_pharmacist`, `pharmacy_admin`, `auditor`;
  permissions as `resource:action` (e.g. `case:read`, `case:review`, `safety:approve`, `audit:read`, `user:manage`).
  Only a human with `safety:approve` may approve a Final Safety Gate hold; AI components are never users.
- **O-7** DB-level `updated_at` trigger.
- **O-8** Least-privilege database roles/GRANTs (Phase 5).
- **O-9** Data retention/deletion policy and its legal basis (needs a real legal review).
