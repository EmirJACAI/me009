"""phase 2d: merge duplicate enum types, free-text states become enums

1. Duplicate PostgreSQL enum types that mirror one Python enum are merged:
   safety.risk_level, specialist.risk_level -> core.risk_level
   prescription.source_type                 -> core.source_type
   specialist.escalation_type               -> safety.escalation_type
2. Free-text state columns become enums (value sets are provisional, docs/DECISIONS.md D-008):
   prescription.ocr_results.status, prescription.prescriptions.ocr_status / verification_status,
   prescription.prescription_items.status, routing.case_graphs.status.
   Nullability is unchanged; conversion is UPPER(value)::enum, so a legacy value that does not
   match fails the whole (transactional) revision loudly. Pre-check, e.g.:
     SELECT DISTINCT status FROM prescription.ocr_results;
     SELECT DISTINCT ocr_status, verification_status FROM prescription.prescriptions;
     SELECT DISTINCT status FROM prescription.prescription_items;
     SELECT DISTINCT status FROM routing.case_graphs;

Revision ID: p2d_enums
Revises: p2c_indexes
"""
from alembic import op

revision = "p2d_enums"
down_revision = "p2c_indexes"
branch_labels = None
depends_on = None

RISK_LEVEL = ("R0", "R1", "R2", "R3", "R4")
SOURCE_TYPE = (
    "USER", "OCR", "SYSTEM", "DATABASE", "SPECIALIST", "EVIDENCE", "PHARMACY", "HUMAN", "EXTERNAL_PROVIDER",
)
ESCALATION_TYPE = ("NONE", "PHARMACIST_REVIEW", "PHYSICIAN_REFERRAL", "EMERGENCY", "BLOCK")

# Duplicates: (schema, table, column, old type, canonical type)
MERGES = (
    ("safety", "risk_assessments", "risk_level", "safety.risk_level", "core.risk_level"),
    ("safety", "final_safety_decisions", "risk_level", "safety.risk_level", "core.risk_level"),
    ("specialist", "specialist_outputs", "risk_level", "specialist.risk_level", "core.risk_level"),
    ("prescription", "prescriptions", "source", "prescription.source_type", "core.source_type"),
    ("specialist", "specialist_outputs", "escalation", "specialist.escalation_type", "safety.escalation_type"),
)

# Old duplicate types that are dropped on upgrade and recreated on downgrade.
OLD_TYPES = (
    ("safety.risk_level", RISK_LEVEL),
    ("specialist.risk_level", RISK_LEVEL),
    ("prescription.source_type", SOURCE_TYPE),
    ("specialist.escalation_type", ESCALATION_TYPE),
)

NEW_TYPES = (
    ("prescription.ocr_status", ("PENDING", "PROCESSING", "COMPLETED", "FAILED")),
    ("prescription.verification_status", ("UNVERIFIED", "NEEDS_REVIEW", "VERIFIED", "REJECTED")),
    ("prescription.item_status", ("EXTRACTED", "NEEDS_REVIEW", "CONFIRMED", "CORRECTED", "REJECTED")),
    ("routing.graph_status",
     ("PENDING", "RUNNING", "COMPLETED", "PARTIAL", "FAILED", "BLOCKED", "CANCELLED")),
)

# (schema, table, column, enum type, default label or None)
STATE_COLUMNS = (
    ("prescription", "ocr_results", "status", "prescription.ocr_status", None),
    ("prescription", "prescriptions", "ocr_status", "prescription.ocr_status", "PENDING"),
    ("prescription", "prescriptions", "verification_status", "prescription.verification_status", "UNVERIFIED"),
    ("prescription", "prescription_items", "status", "prescription.item_status", "EXTRACTED"),
    ("routing", "case_graphs", "status", "routing.graph_status", "PENDING"),
)


def _create_type(name: str, labels: tuple[str, ...]) -> None:
    values = ", ".join(f"'{label}'" for label in labels)
    op.execute(f"CREATE TYPE {name} AS ENUM ({values})")


def upgrade() -> None:
    for schema, table, column, _old, canonical in MERGES:
        op.execute(
            f"ALTER TABLE {schema}.{table} ALTER COLUMN {column} "
            f"TYPE {canonical} USING {column}::text::{canonical}"
        )
    for name, _labels in OLD_TYPES:
        op.execute(f"DROP TYPE {name}")

    for name, labels in NEW_TYPES:
        _create_type(name, labels)
    for schema, table, column, enum_type, default in STATE_COLUMNS:
        target = f"{schema}.{table}"
        op.execute(
            f"ALTER TABLE {target} ALTER COLUMN {column} "
            f"TYPE {enum_type} USING upper({column})::{enum_type}"
        )
        if default is not None:
            op.execute(f"ALTER TABLE {target} ALTER COLUMN {column} SET DEFAULT '{default}'")


def downgrade() -> None:
    for schema, table, column, _enum_type, default in reversed(STATE_COLUMNS):
        target = f"{schema}.{table}"
        if default is not None:
            op.execute(f"ALTER TABLE {target} ALTER COLUMN {column} DROP DEFAULT")
        op.execute(f"ALTER TABLE {target} ALTER COLUMN {column} TYPE varchar(64) USING {column}::text")
    for name, _labels in reversed(NEW_TYPES):
        op.execute(f"DROP TYPE {name}")

    for name, labels in OLD_TYPES:
        _create_type(name, labels)
    for schema, table, column, old, _canonical in reversed(MERGES):
        op.execute(
            f"ALTER TABLE {schema}.{table} ALTER COLUMN {column} "
            f"TYPE {old} USING {column}::text::{old}"
        )
