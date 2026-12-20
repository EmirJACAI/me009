"""Helpers for database-level migration tests (synthetic data only)."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import text

from app.db.schemas import PROJECT_SCHEMAS

SCHEMA_LIST = ",".join(f"'{s}'" for s in PROJECT_SCHEMAS)

_SNAPSHOT_QUERIES = {
    "columns": f"""
        select table_schema, table_name, column_name, data_type, udt_schema, udt_name,
               character_maximum_length, numeric_precision, numeric_scale, is_nullable, column_default
        from information_schema.columns where table_schema in ({SCHEMA_LIST}) order by 1, 2, 3""",
    "constraints": f"""
        select conrelid::regclass::text, conname, contype::text, pg_get_constraintdef(oid)
        from pg_constraint
        where connamespace in (select oid from pg_namespace where nspname in ({SCHEMA_LIST})) order by 1, 2""",
    "indexes": f"""
        select schemaname, tablename, indexname, indexdef
        from pg_indexes where schemaname in ({SCHEMA_LIST}) order by 1, 2, 3""",
    "enums": f"""
        select n.nspname, t.typname, array_agg(e.enumlabel::text order by e.enumsortorder)
        from pg_type t join pg_namespace n on n.oid = t.typnamespace
        join pg_enum e on e.enumtypid = t.oid
        where n.nspname in ({SCHEMA_LIST}) group by 1, 2 order by 1, 2""",
    "triggers": f"""
        select tgrelid::regclass::text, tgname from pg_trigger
        where not tgisinternal and tgrelid in (
            select c.oid from pg_class c join pg_namespace n on n.oid = c.relnamespace
            where n.nspname in ({SCHEMA_LIST})) order by 1, 2""",
    "functions": f"""
        select n.nspname, p.proname from pg_proc p join pg_namespace n on n.oid = p.pronamespace
        where n.nspname in ({SCHEMA_LIST}) order by 1, 2""",
}


def schema_snapshot(engine) -> dict[str, list]:
    """Catalog snapshot of everything the migrations own (compare before/after round trips)."""
    with engine.connect() as conn:
        return {name: [tuple(row) for row in conn.execute(text(sql)).all()]
                for name, sql in _SNAPSHOT_QUERIES.items()}


def seed_phase1_rows(conn) -> dict[str, uuid.UUID]:
    """Insert synthetic rows using only the revision-7f5551010cd2 schema (no defaults exist there)."""
    ids = {k: uuid.uuid4() for k in ("case", "loc", "med", "rx", "spec")}
    now = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    p = {**ids, "now": now}
    statements = [
        "insert into core.cases (id, case_number, status, source_type, current_confidence, created_at, updated_at)"
        " values (:case, 'SYNTH-0001', 'RECEIVED', 'USER', 0.5, :now, :now)",
        "insert into clinical.patient_contexts (id, case_id, age, weight, created_at, updated_at)"
        " values (gen_random_uuid(), :case, 40, 70.5, :now, :now)",
        "insert into clinical.labs (id, case_id, test_name, value, numeric_value, created_at, updated_at)"
        " values (gen_random_uuid(), :case, 'synthetic-test', '5.5', 5.5, :now, :now)",
        "insert into clinical.vital_signs (id, case_id, vital_type, value, numeric_value, created_at, updated_at)"
        " values (gen_random_uuid(), :case, 'synthetic-vital', '36.6', 36.6, :now, :now)",
        "insert into clinical.symptoms (id, case_id, symptom_name, onset_date, created_at, updated_at)"
        " values (gen_random_uuid(), :case, 'synthetic', '2026-03-15 23:30:00+00', :now, :now)",
        "insert into medication.medications (id, canonical_name, created_at, updated_at)"
        " values (:med, 'synthetic-medication', :now, :now)",
        "insert into pharmacy.batches (id, medication_id, batch_number, expiry_date, created_at, updated_at)"
        " values (gen_random_uuid(), :med, 'B-1', '2027-06-30 00:00:00+00', :now, :now)",
        "insert into pharmacy.locations (id, name, created_at, updated_at)"
        " values (:loc, 'synthetic-pharmacy', :now, :now)",
        "insert into pharmacy.inventory (id, location_id, medication_id, quantity_on_hand, updated_at)"
        " values (gen_random_uuid(), :loc, :med, 12.5, :now)",
        "insert into pharmacy.prices (id, medication_id, unit_price, currency, effective_date, created_at)"
        " values (gen_random_uuid(), :med, 1234.56789, 'IRR', :now, :now)",
        "insert into pharmacy.storage_records (id, location_id, temperature_celsius, humidity_percent, recorded_at)"
        " values (gen_random_uuid(), :loc, 4.25, 45.5, :now)",
        "insert into evidence.sources (id, source_type, title, publication_date, created_at, updated_at)"
        " values (gen_random_uuid(), 'OFFICIAL_LABEL', 'synthetic source', '2025-12-31 22:00:00+00', :now, :now)",
        "insert into prescription.prescriptions (id, case_id, source, ocr_status, verification_status,"
        " created_at, updated_at) values (:rx, :case, 'OCR', 'pending', 'Verified', :now, :now)",
        "insert into prescription.ocr_results (id, prescription_id, provider, raw_text, confidence, status,"
        " created_at, updated_at) values (gen_random_uuid(), :rx, 'synthetic', 'text', 0.9, 'completed', :now, :now)",
        "insert into prescription.prescription_items (id, prescription_id, line_number, raw_text, quantity, status,"
        " created_at, updated_at) values (gen_random_uuid(), :rx, 1, 'synthetic line', 2.5, 'extracted', :now, :now)",
        "insert into routing.case_graphs (id, case_id, status, created_at, updated_at)"
        " values (gen_random_uuid(), :case, 'running', :now, :now)",
        "insert into safety.risk_assessments (id, case_id, risk_level, confidence, created_at)"
        " values (gen_random_uuid(), :case, 'R2', 0.8, :now)",
        "insert into safety.final_safety_decisions (id, case_id, approved, risk_level, decision_summary, created_at)"
        " values (gen_random_uuid(), :case, false, 'R3', 'synthetic', :now)",
        "insert into specialist.specialists (id, code, name, category, mission, status, created_at, updated_at)"
        " values (:spec, 'synthetic-spec', 'Synthetic', 'test', 'test mission', 'ACTIVE', :now, :now)",
        "insert into specialist.specialist_outputs (id, case_id, specialist_id, status, risk_level, escalation,"
        " created_at, updated_at) values (gen_random_uuid(), :case, :spec, 'COMPLETED', 'R1', 'BLOCK', :now, :now)",
    ]
    for sql in statements:
        conn.execute(text(sql), p)
    return ids
