"""phase 2c: missing foreign-key indexes, redundant unique indexes removed

Adds 5 indexes on foreign-key columns that had none, and drops 6 unique *indexes* that duplicate an
existing UNIQUE constraint on the same column (docs/DECISIONS.md D-009). The constraints remain.

CREATE INDEX takes a short write lock. The tables are small at this stage; on a large populated
database run this revision in a maintenance window.

Revision ID: p2c_indexes
Revises: p2b_numeric_date_checks
"""
from alembic import op

revision = "p2c_indexes"
down_revision = "p2b_numeric_date_checks"
branch_labels = None
depends_on = None

# (schema, table, index name, column)
NEW_INDEXES = (
    ("evidence", "claim_sources", "ix_claim_sources_evidence_record_id", "evidence_record_id"),
    ("pharmacy", "inventory", "ix_inventory_batch_id", "batch_id"),
    ("prescription", "prescription_items", "ix_prescription_items_active_ingredient_id", "active_ingredient_id"),
    ("pharmacy", "prices", "ix_prices_location_id", "location_id"),
    ("pharmacy", "storage_records", "ix_storage_records_batch_id", "batch_id"),
)

# Redundant with UNIQUE constraints uq_<table>_<column> (same column).
REDUNDANT_UNIQUE_INDEXES = (
    ("core", "cases", "ix_cases_case_number", "case_number"),
    ("clinical", "patient_contexts", "ix_patient_contexts_case_id", "case_id"),
    ("medication", "active_ingredients", "ix_active_ingredients_name", "name"),
    ("medication", "active_ingredients", "ix_active_ingredients_normalized_name", "normalized_name"),
    ("routing", "triggers", "ix_triggers_code", "code"),
    ("specialist", "specialists", "ix_specialists_code", "code"),
)


def upgrade() -> None:
    for schema, table, name, column in NEW_INDEXES:
        op.execute(f"CREATE INDEX {name} ON {schema}.{table} ({column})")
    for schema, _table, name, _column in REDUNDANT_UNIQUE_INDEXES:
        op.execute(f"DROP INDEX {schema}.{name}")


def downgrade() -> None:
    for schema, table, name, column in reversed(REDUNDANT_UNIQUE_INDEXES):
        op.execute(f"CREATE UNIQUE INDEX {name} ON {schema}.{table} ({column})")
    for schema, _table, name, _column in reversed(NEW_INDEXES):
        op.execute(f"DROP INDEX {schema}.{name}")
