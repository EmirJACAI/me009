"""phase 2b: exact numeric types, calendar dates, integrity CHECKs

* money / stock / dose quantities FLOAT -> NUMERIC (docs/DECISIONS.md D-005)
  Values are rounded to the new scale on upgrade (e.g. price to 4 decimals).
* expiry / publication / onset timestamptz -> DATE using the UTC calendar date (D-006)
* plausibility CHECKs, not clinical rules (D-007) and ISO-4217 currency shape (D-004)

Upgrade fails loudly (nothing is applied: PostgreSQL DDL is transactional) if existing rows
violate a new CHECK. Pre-check, e.g.:
  SELECT count(*) FROM clinical.patient_contexts WHERE age < 0 OR age > 150 OR weight <= 0 OR weight > 700;
  SELECT count(*) FROM pharmacy.prices WHERE currency !~ '^[A-Z]{3}$';

Revision ID: p2b_numeric_date_checks
Revises: p2a_server_defaults
"""
from alembic import op

revision = "p2b_numeric_date_checks"
down_revision = "p2a_server_defaults"
branch_labels = None
depends_on = None

# (schema, table, column, new type, DB default introduced by this revision or None)
NUMERIC_COLUMNS = (
    ("pharmacy", "prices", "unit_price", "numeric(18,4)", None),
    ("pharmacy", "inventory", "quantity_on_hand", "numeric(14,3)", "0"),
    ("prescription", "prescription_items", "quantity", "numeric(14,3)", None),
    ("clinical", "patient_contexts", "weight", "numeric(6,2)", None),
    ("clinical", "labs", "numeric_value", "numeric", None),
    ("clinical", "vital_signs", "numeric_value", "numeric", None),
    ("pharmacy", "storage_records", "temperature_celsius", "numeric(6,2)", None),
    ("pharmacy", "storage_records", "humidity_percent", "numeric(5,2)", None),
)

DATE_COLUMNS = (
    ("pharmacy", "batches", "expiry_date"),
    ("evidence", "sources", "publication_date"),
    ("clinical", "symptoms", "onset_date"),
)

# (schema, table, constraint name, condition)
CHECKS = (
    ("pharmacy", "prices", "price_currency_format", "currency ~ '^[A-Z]{3}$'"),
    ("clinical", "patient_contexts", "patient_age_range", "age IS NULL OR (age >= 0 AND age <= 150)"),
    ("clinical", "patient_contexts", "patient_weight_range", "weight IS NULL OR (weight > 0 AND weight <= 700)"),
    ("pharmacy", "storage_records", "storage_temperature_floor",
     "temperature_celsius IS NULL OR temperature_celsius >= -273.15"),
    ("pharmacy", "storage_records", "storage_humidity_range",
     "humidity_percent IS NULL OR (humidity_percent >= 0 AND humidity_percent <= 100)"),
    ("prescription", "prescription_items", "rx_item_line_number_positive", "line_number >= 1"),
    ("prescription", "prescription_items", "rx_item_quantity_positive", "quantity IS NULL OR quantity > 0"),
    ("medication", "medication_versions", "version_number_positive", "version_number >= 1"),
    ("specialist", "specialist_versions", "version_number_positive", "version_number >= 1"),
)


def _retype(schema: str, table: str, column: str, new_type: str) -> None:
    op.execute(
        f"ALTER TABLE {schema}.{table} ALTER COLUMN {column} TYPE {new_type} USING {column}::{new_type}"
    )


def upgrade() -> None:
    for schema, table, column, new_type, default in NUMERIC_COLUMNS:
        _retype(schema, table, column, new_type)
        if default is not None:
            op.execute(f"ALTER TABLE {schema}.{table} ALTER COLUMN {column} SET DEFAULT {default}")
    for schema, table, column in DATE_COLUMNS:
        op.execute(
            f"ALTER TABLE {schema}.{table} ALTER COLUMN {column} TYPE date "
            f"USING ({column} AT TIME ZONE 'UTC')::date"
        )
    for schema, table, name, condition in CHECKS:
        op.execute(f"ALTER TABLE {schema}.{table} ADD CONSTRAINT {name} CHECK ({condition})")


def downgrade() -> None:
    for schema, table, name, _condition in reversed(CHECKS):
        op.execute(f"ALTER TABLE {schema}.{table} DROP CONSTRAINT {name}")
    for schema, table, column in reversed(DATE_COLUMNS):
        op.execute(
            f"ALTER TABLE {schema}.{table} ALTER COLUMN {column} TYPE timestamptz "
            f"USING ({column}::timestamp AT TIME ZONE 'UTC')"
        )
    for schema, table, column, _new_type, default in reversed(NUMERIC_COLUMNS):
        if default is not None:
            op.execute(f"ALTER TABLE {schema}.{table} ALTER COLUMN {column} DROP DEFAULT")
        _retype(schema, table, column, "double precision")
