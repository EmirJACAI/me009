"""Policy tests on the ORM metadata (no database needed).

They encode the Phase 2 decisions (docs/DECISIONS.md) so they cannot silently regress.
"""

import sqlalchemy as sa
import pytest

import app.models  # noqa: F401  (registers all models)
from app.db.base import Base

pytestmark = pytest.mark.unit

TABLES = list(Base.metadata.tables.values())
CONFIDENCE_FLOATS = {
    "core.cases.current_confidence",
    "prescription.ocr_results.confidence",
    "prescription.prescription_items.drug_identification_confidence",
    "prescription.prescription_items.ocr_confidence",
    "prescription.prescriptions.ocr_confidence",
    "routing.case_triggers.confidence",
    "safety.risk_assessments.confidence",
    "specialist.specialist_outputs.confidence",
}


def test_float_is_used_only_for_confidence_scores():
    floats = {f"{t.fullname}.{c.name}" for t in TABLES for c in t.c if isinstance(c.type, sa.Float)}
    assert floats == CONFIDENCE_FLOATS


def test_every_confidence_float_has_a_range_check():
    for fullname in CONFIDENCE_FLOATS:
        schema, table, column = fullname.split(".")
        t = Base.metadata.tables[f"{schema}.{table}"]
        checks = [str(k.sqltext) for k in t.constraints if isinstance(k, sa.CheckConstraint)]
        assert any(column in c and ">= 0" in c and "<= 1" in c for c in checks), fullname


def test_money_and_quantities_are_numeric():
    expected = {
        "pharmacy.prices.unit_price": (18, 4),
        "pharmacy.inventory.quantity_on_hand": (14, 3),
        "prescription.prescription_items.quantity": (14, 3),
        "clinical.patient_contexts.weight": (6, 2),
        "pharmacy.storage_records.temperature_celsius": (6, 2),
        "pharmacy.storage_records.humidity_percent": (5, 2),
    }
    for fullname, (precision, scale) in expected.items():
        schema, table, column = fullname.split(".")
        col = Base.metadata.tables[f"{schema}.{table}"].c[column]
        assert isinstance(col.type, sa.Numeric) and not isinstance(col.type, sa.Float), fullname
        assert (col.type.precision, col.type.scale) == (precision, scale), fullname


def test_calendar_dates_are_date_columns():
    for fullname in ("pharmacy.batches.expiry_date", "evidence.sources.publication_date",
                     "clinical.symptoms.onset_date"):
        schema, table, column = fullname.split(".")
        assert isinstance(Base.metadata.tables[f"{schema}.{table}"].c[column].type, sa.Date), fullname


def test_ids_and_timestamps_have_server_defaults():
    for t in TABLES:
        assert t.c.id.server_default is not None, f"{t.fullname}.id"
        for name in ("created_at", "updated_at"):
            if name in t.c:
                assert t.c[name].server_default is not None, f"{t.fullname}.{name}"


def test_every_foreign_key_column_is_indexed():
    for t in TABLES:
        leading = set()
        for ix in t.indexes:
            leading.add(next(iter(ix.columns)).name)
        for k in t.constraints:
            if isinstance(k, (sa.UniqueConstraint, sa.PrimaryKeyConstraint)):
                leading.add(next(iter(k.columns)).name)
        for fk in t.foreign_keys:
            assert fk.parent.name in leading, f"unindexed FK {t.fullname}.{fk.parent.name}"


def test_no_unique_index_duplicates_a_unique_constraint():
    for t in TABLES:
        constraint_cols = {
            tuple(c.name for c in k.columns)
            for k in t.constraints
            if isinstance(k, (sa.UniqueConstraint, sa.PrimaryKeyConstraint))
        }
        for ix in t.indexes:
            if ix.unique:
                assert tuple(c.name for c in ix.columns) not in constraint_cols, f"{t.fullname}.{ix.name}"


def test_each_python_enum_maps_to_exactly_one_postgres_type():
    mapping: dict[type, set[tuple[str, str]]] = {}
    for t in TABLES:
        for c in t.c:
            if isinstance(c.type, sa.Enum):
                mapping.setdefault(c.type.enum_class, set()).add((c.type.schema, c.type.name))
    duplicated = {k.__name__: v for k, v in mapping.items() if len(v) != 1}
    assert not duplicated, duplicated


def test_state_columns_use_enums_not_free_text():
    for fullname in (
        "prescription.ocr_results.status",
        "prescription.prescriptions.ocr_status",
        "prescription.prescriptions.verification_status",
        "prescription.prescription_items.status",
        "routing.case_graphs.status",
    ):
        schema, table, column = fullname.split(".")
        assert isinstance(Base.metadata.tables[f"{schema}.{table}"].c[column].type, sa.Enum), fullname


def test_credentials_are_never_stored_in_plaintext_columns():
    for t in Base.metadata.tables.values():
        for c in t.c:
            assert c.name not in {"password", "secret", "token", "api_key"}, f"{t.fullname}.{c.name}"
    users = Base.metadata.tables["auth.users"]
    assert "password_hash" in users.c
    refresh = Base.metadata.tables["auth.refresh_tokens"]
    assert "token_hash" in refresh.c and "token" not in refresh.c


def test_prices_require_an_explicit_currency():
    col = Base.metadata.tables["pharmacy.prices"].c.currency
    assert col.default is None and col.server_default is None and not col.nullable
