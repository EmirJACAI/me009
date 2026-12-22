"""Phase 2 migrations against real PostgreSQL, synthetic data only."""

from datetime import date, datetime, timezone
from decimal import Decimal

import pytest
from alembic import command
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError, IntegrityError

from tests.integration.helpers import schema_snapshot, seed_phase1_rows

pytestmark = pytest.mark.integration

PHASE1_HEAD = "7f5551010cd2"
PHASE2_REVISIONS = [
    "p2a_server_defaults",
    "p2b_numeric_date_checks",
    "p2c_indexes",
    "p2d_enums",
    "p2e_auth",
    "p2f_audit_append_only",
]
PHC_HASH = "$argon2id$v=19$m=65536,t=3,p=4$c3ludGhldGljc2FsdA$c3ludGhldGljaGFzaA"


@pytest.fixture
def head_engine(scratch_database_url, alembic_config):
    command.upgrade(alembic_config(scratch_database_url), "head")
    engine = create_engine(scratch_database_url)
    yield engine
    engine.dispose()


@pytest.fixture
def base_rows(head_engine):
    """Minimal valid parent rows created at head purely through server defaults."""
    with head_engine.begin() as conn:
        def one(sql, **params):
            return conn.execute(text(sql), params).scalar_one()

        rows = {
            "case": one("insert into core.cases (case_number, source_type) values ('SYNTH-1','USER') returning id"),
            "med": one("insert into medication.medications (canonical_name) values ('synthetic') returning id"),
            "loc": one("insert into pharmacy.locations (name) values ('synthetic') returning id"),
            "user": one("insert into auth.users (username, display_name, password_hash)"
                        " values ('synth_user','Synthetic', :h) returning id", h=PHC_HASH),
        }
        rows["rx"] = one("insert into prescription.prescriptions (case_id, source) values (:c,'OCR') returning id",
                         c=rows["case"])
    return rows


def _fails(engine, sql, params, match, exc=IntegrityError):
    with pytest.raises(exc, match=match):
        with engine.begin() as conn:
            conn.execute(text(sql), params)


def test_each_phase2_revision_is_exactly_reversible(scratch_database_url, alembic_config):
    cfg = alembic_config(scratch_database_url)
    engine = create_engine(scratch_database_url)
    try:
        command.upgrade(cfg, PHASE1_HEAD)
        for revision in PHASE2_REVISIONS:
            before = schema_snapshot(engine)
            command.upgrade(cfg, revision)
            assert schema_snapshot(engine) != before, f"{revision} changed nothing"
            command.downgrade(cfg, "-1")
            assert schema_snapshot(engine) == before, f"downgrade of {revision} is not exact"
            command.upgrade(cfg, revision)
    finally:
        engine.dispose()


def test_data_survives_upgrade_and_downgrade(scratch_database_url, alembic_config):
    # A non-UTC session time zone proves the date conversion does not depend on it.
    url = scratch_database_url.update_query_dict({"options": "-c TimeZone=Asia/Tehran"})
    cfg = alembic_config(url)
    engine = create_engine(url)
    try:
        command.upgrade(cfg, PHASE1_HEAD)
        with engine.begin() as conn:
            seed_phase1_rows(conn)

        command.upgrade(cfg, "head")
        with engine.connect() as conn:
            def one(sql):
                return conn.execute(text(sql)).scalar_one()

            assert one("select unit_price from pharmacy.prices") == Decimal("1234.5679")
            assert one("select currency from pharmacy.prices") == "IRR"
            assert one("select quantity_on_hand from pharmacy.inventory") == Decimal("12.500")
            assert one("select quantity from prescription.prescription_items") == Decimal("2.500")
            assert one("select weight from clinical.patient_contexts") == Decimal("70.50")
            assert one("select numeric_value from clinical.labs") == Decimal("5.5")
            assert one("select temperature_celsius from pharmacy.storage_records") == Decimal("4.25")
            assert one("select humidity_percent from pharmacy.storage_records") == Decimal("45.50")
            assert one("select expiry_date from pharmacy.batches") == date(2027, 6, 30)
            assert one("select onset_date from clinical.symptoms") == date(2026, 3, 15)
            assert one("select publication_date from evidence.sources") == date(2025, 12, 31)
            assert one("select ocr_status::text from prescription.prescriptions") == "PENDING"
            assert one("select verification_status::text from prescription.prescriptions") == "VERIFIED"
            assert one("select status::text from prescription.ocr_results") == "COMPLETED"
            assert one("select status::text from prescription.prescription_items") == "EXTRACTED"
            assert one("select status::text from routing.case_graphs") == "RUNNING"
            assert one("select risk_level::text from safety.risk_assessments") == "R2"
            assert one("select risk_level::text from safety.final_safety_decisions") == "R3"
            assert one("select risk_level::text from specialist.specialist_outputs") == "R1"
            assert one("select escalation::text from specialist.specialist_outputs") == "BLOCK"
            assert one("select source::text from prescription.prescriptions") == "OCR"
            assert one("select count(*) from core.cases") == 1

        command.downgrade(cfg, PHASE1_HEAD)
        with engine.connect() as conn:
            def one(sql):
                return conn.execute(text(sql)).scalar_one()

            assert one("select unit_price from pharmacy.prices") == pytest.approx(1234.5679)
            assert one("select weight from clinical.patient_contexts") == pytest.approx(70.5)
            assert one("select expiry_date from pharmacy.batches") == datetime(2027, 6, 30, tzinfo=timezone.utc)
            # The time-of-day part cannot be restored (D-006); the calendar day is preserved.
            assert one("select onset_date from clinical.symptoms") == datetime(2026, 3, 15, tzinfo=timezone.utc)
            assert one("select ocr_status from prescription.prescriptions") == "PENDING"
            assert one("select status from routing.case_graphs") == "RUNNING"
            assert one("select risk_level::text from safety.risk_assessments") == "R2"
            assert one("select escalation::text from specialist.specialist_outputs") == "BLOCK"
            assert one("select count(*) from core.cases") == 1
    finally:
        engine.dispose()


def test_minimal_inserts_work_through_server_defaults(head_engine, base_rows):
    with head_engine.begin() as conn:
        def row(sql, **params):
            return conn.execute(text(sql), params).one()

        assert row("select status::text, current_confidence, created_at is not null, updated_at is not null"
                   " from core.cases where id=:i", i=base_rows["case"]) == ("RECEIVED", 0.0, True, True)
        assert row("select ocr_status::text, verification_status::text from prescription.prescriptions"
                   " where id=:i", i=base_rows["rx"]) == ("PENDING", "UNVERIFIED")
        assert row("insert into prescription.prescription_items (prescription_id, line_number, raw_text)"
                   " values (:r, 1, 'x') returning status::text", r=base_rows["rx"]) == ("EXTRACTED",)
        graph = conn.execute(text("insert into routing.case_graphs (case_id) values (:c) returning id, status::text"),
                             {"c": base_rows["case"]}).one()
        assert graph[1] == "PENDING"
        assert row("insert into routing.case_graph_nodes (case_graph_id) values (:g)"
                   " returning status::text, priority", g=graph[0]) == ("PENDING", 0)
        assert row("insert into specialist.specialists (code, name, category, mission)"
                   " values ('s1','S','c','m') returning status::text") == ("ACTIVE",)
        assert row("insert into pharmacy.inventory (location_id, medication_id) values (:l, :m)"
                   " returning quantity_on_hand", l=base_rows["loc"], m=base_rows["med"]) == (Decimal("0.000"),)
        assert row("insert into pharmacy.storage_records (location_id) values (:l)"
                   " returning recorded_at is not null", l=base_rows["loc"]) == (True,)


@pytest.mark.parametrize(
    ("sql", "match"),
    [
        ("insert into clinical.patient_contexts (case_id, age) values (:case, 200)", "patient_age_range"),
        ("insert into clinical.patient_contexts (case_id, weight) values (:case, 0)", "patient_weight_range"),
        ("insert into pharmacy.prices (medication_id, unit_price, currency, effective_date)"
         " values (:med, 1, 'usd', now())", "price_currency_format"),
        ("insert into pharmacy.prices (medication_id, unit_price, effective_date)"
         " values (:med, 1, now())", "null value in column .currency."),
        ("insert into pharmacy.prices (medication_id, unit_price, currency, effective_date)"
         " values (:med, -1, 'IRR', now())", "price_nonnegative_unit_price"),
        ("insert into pharmacy.inventory (location_id, medication_id, quantity_on_hand)"
         " values (:loc, :med, -1)", "inventory_nonnegative_quantity"),
        ("insert into pharmacy.storage_records (location_id, humidity_percent) values (:loc, 120)",
         "storage_humidity_range"),
        ("insert into pharmacy.storage_records (location_id, temperature_celsius) values (:loc, -300)",
         "storage_temperature_floor"),
        ("insert into prescription.prescription_items (prescription_id, line_number, raw_text, quantity)"
         " values (:rx, 1, 'x', 0)", "rx_item_quantity_positive"),
        ("insert into prescription.prescription_items (prescription_id, line_number, raw_text)"
         " values (:rx, 0, 'x')", "rx_item_line_number_positive"),
        ("insert into medication.medication_versions (medication_id, version_number, data)"
         " values (:med, 0, '{}')", "version_number_positive"),
        ("insert into auth.users (username, display_name, password_hash) values ('plain_user','P','hunter2')",
         "user_password_hash_phc_format"),
        ("insert into auth.users (username, display_name, password_hash)"
         " values ('Upper_User','P','$argon2id$x')", "user_username_lowercase"),
        ("insert into auth.users (username, display_name, password_hash) values ('ab','P','$argon2id$x')",
         "user_username_min_length"),
        ("insert into auth.users (username, email, display_name, password_hash)"
         " values ('mail_user','A@B.C','P','$argon2id$x')", "user_email_lowercase"),
        ("insert into auth.users (username, display_name, password_hash) values ('synth_user','P','$argon2id$x')",
         "uq_users_username"),
        ("insert into auth.roles (code, name) values ('Bad Code','x')", "role_code_format"),
        ("insert into auth.permissions (code) values ('nocolon')", "permission_code_format"),
        ("insert into auth.refresh_tokens (user_id, family_id, token_hash, expires_at)"
         " values (:user, gen_random_uuid(), 'nothex', now() + interval '1 day')", "refresh_token_hash_format"),
        ("insert into auth.refresh_tokens (user_id, family_id, token_hash, expires_at)"
         " values (:user, gen_random_uuid(), repeat('a', 64), now() - interval '1 day')",
         "refresh_token_expiry_after_issue"),
        ("insert into prescription.prescriptions (case_id, source, ocr_status) values (:case, 'OCR', 'oops')",
         "invalid input value for enum"),
    ],
)
def test_constraints_reject_bad_data(head_engine, base_rows, sql, match):
    _fails(head_engine, sql, base_rows, match, exc=DBAPIError)


@pytest.mark.parametrize("table", ["events", "human_oversight_events"])
def test_audit_tables_are_append_only(head_engine, base_rows, table):
    insert = {
        "events": "insert into audit.events (actor, event_type, action) values ('system:test','t','a')",
        "human_oversight_events": "insert into audit.human_oversight_events (case_id, actor, action)"
                                  " values (:case, 'user:test', 'approve')",
    }[table]
    with head_engine.begin() as conn:
        conn.execute(text(insert), base_rows)

    _fails(head_engine, f"update audit.{table} set actor = 'tampered'", {}, "append-only")
    _fails(head_engine, f"delete from audit.{table}", {}, "append-only")
    _fails(head_engine, f"truncate audit.{table}", {}, "append-only")
    with head_engine.connect() as conn:
        assert conn.execute(text(f"select count(*) from audit.{table}")).scalar_one() == 1

    # Documented retention path: a deliberate DBA action (D-012), never an application operation.
    with head_engine.begin() as conn:
        conn.execute(text(f"alter table audit.{table} disable trigger trg_{table}_append_only"))
        conn.execute(text(f"delete from audit.{table}"))
        conn.execute(text(f"alter table audit.{table} enable trigger trg_{table}_append_only"))
        assert conn.execute(text(f"select count(*) from audit.{table}")).scalar_one() == 0
        conn.execute(text(insert), base_rows)

    # Protection is active again after the purge window.
    _fails(head_engine, f"update audit.{table} set actor = 'x'", {}, "append-only")


def test_users_are_referenced_with_restrict(head_engine, base_rows):
    with head_engine.begin() as conn:
        conn.execute(text("update core.cases set created_by_user_id = :u where id = :c"),
                     {"u": base_rows["user"], "c": base_rows["case"]})
        conn.execute(text("insert into audit.events (actor, actor_user_id, event_type, action)"
                          " values ('user:synth', :u, 't', 'a')"), {"u": base_rows["user"]})
    _fails(head_engine, "delete from auth.users where id = :user", base_rows, "foreign key")


def test_enum_types_are_consolidated(head_engine):
    expected = {
        "clinical.data_status", "core.case_status", "core.risk_level", "core.source_type",
        "evidence.evidence_source_type", "evidence.evidence_verification_status",
        "prescription.item_status", "prescription.ocr_status", "prescription.verification_status",
        "routing.graph_edge_type", "routing.graph_node_status", "routing.graph_status",
        "safety.escalation_type", "safety.red_flag_severity",
        "specialist.recommendation_type", "specialist.specialist_output_status", "specialist.specialist_status",
    }
    actual = {f"{schema}.{name}" for schema, name, _labels in schema_snapshot(head_engine)["enums"]}
    assert actual == expected
