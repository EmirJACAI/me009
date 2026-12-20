"""phase 2a: server-side defaults

Adds database-level defaults so that raw SQL, migrations and future workers behave like the ORM:
``id`` -> gen_random_uuid(), ``created_at``/``updated_at`` -> now(), and state defaults.
``core.cases.current_confidence`` gets default 0 (unassessed), see docs/DECISIONS.md D-003.
Event-time columns ``storage_records.recorded_at`` and ``case_triggers.detected_at`` default to now().
No data is modified. ``updated_at`` is still maintained by the ORM only (D-002).

Revision ID: p2a_server_defaults
Revises: 7f5551010cd2
"""
from alembic import op
import sqlalchemy as sa

revision = "p2a_server_defaults"
down_revision = "7f5551010cd2"
branch_labels = None
depends_on = None

# (schema, table, has_created_at, has_updated_at) for the 44 original tables.
TABLES = (
    ("audit", "events", True, False),
    ("audit", "human_oversight_events", True, False),
    ("clinical", "allergies", True, True),
    ("clinical", "conditions", True, True),
    ("clinical", "labs", True, True),
    ("clinical", "patient_contexts", True, True),
    ("clinical", "patient_data_status", True, True),
    ("clinical", "symptoms", True, True),
    ("clinical", "vital_signs", True, True),
    ("core", "case_metadata", True, True),
    ("core", "cases", True, True),
    ("evidence", "claim_sources", True, False),
    ("evidence", "claims", True, False),
    ("evidence", "records", True, True),
    ("evidence", "sources", True, True),
    ("medication", "active_ingredients", True, True),
    ("medication", "medication_aliases", True, True),
    ("medication", "medication_versions", True, False),
    ("medication", "medications", True, True),
    ("pharmacy", "batches", True, True),
    ("pharmacy", "inventory", False, True),
    ("pharmacy", "locations", True, True),
    ("pharmacy", "prices", True, False),
    ("pharmacy", "storage_records", False, False),
    ("prescription", "ocr_results", True, True),
    ("prescription", "prescription_items", True, True),
    ("prescription", "prescriptions", True, True),
    ("routing", "case_graph_edges", True, False),
    ("routing", "case_graph_nodes", True, True),
    ("routing", "case_graphs", True, True),
    ("routing", "case_triggers", False, False),
    ("routing", "specialist_dependencies", True, False),
    ("routing", "trigger_specialists", True, False),
    ("routing", "triggers", True, True),
    ("safety", "conflicts", True, False),
    ("safety", "escalations", True, False),
    ("safety", "final_safety_decisions", True, False),
    ("safety", "independent_checks", True, False),
    ("safety", "red_flags", True, False),
    ("safety", "risk_assessments", True, False),
    ("specialist", "specialist_capabilities", True, True),
    ("specialist", "specialist_outputs", True, True),
    ("specialist", "specialist_versions", True, False),
    ("specialist", "specialists", True, True),
)

# (schema, table, column, default SQL)
STATE_DEFAULTS = (
    ("core", "cases", "status", "'RECEIVED'"),
    ("core", "cases", "current_confidence", "0"),
    ("routing", "case_graph_nodes", "status", "'PENDING'"),
    ("routing", "case_graph_nodes", "priority", "0"),
    ("specialist", "specialists", "status", "'ACTIVE'"),
    ("pharmacy", "storage_records", "recorded_at", "now()"),
    ("routing", "case_triggers", "detected_at", "now()"),
)


def upgrade() -> None:
    for schema, table, has_created, has_updated in TABLES:
        op.alter_column(table, "id", schema=schema, server_default=sa.text("gen_random_uuid()"))
        if has_created:
            op.alter_column(table, "created_at", schema=schema, server_default=sa.text("now()"))
        if has_updated:
            op.alter_column(table, "updated_at", schema=schema, server_default=sa.text("now()"))
    for schema, table, column, default in STATE_DEFAULTS:
        op.alter_column(table, column, schema=schema, server_default=sa.text(default))


def downgrade() -> None:
    for schema, table, column, _default in reversed(STATE_DEFAULTS):
        op.alter_column(table, column, schema=schema, server_default=None)
    for schema, table, has_created, has_updated in reversed(TABLES):
        if has_updated:
            op.alter_column(table, "updated_at", schema=schema, server_default=None)
        if has_created:
            op.alter_column(table, "created_at", schema=schema, server_default=None)
        op.alter_column(table, "id", schema=schema, server_default=None)
