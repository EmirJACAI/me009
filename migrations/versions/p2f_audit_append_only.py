"""phase 2f: audit tables are append-only

Row triggers reject UPDATE and DELETE, statement triggers reject TRUNCATE on
audit.events and audit.human_oversight_events (docs/DECISIONS.md D-012).
A retention purge is a deliberate DBA action: ALTER TABLE ... DISABLE TRIGGER, never an app operation.

Revision ID: p2f_audit_append_only
Revises: p2e_auth
"""
from alembic import op

revision = "p2f_audit_append_only"
down_revision = "p2e_auth"
branch_labels = None
depends_on = None

TABLES = ("events", "human_oversight_events")

FUNCTION_SQL = """
CREATE FUNCTION audit.reject_modification() RETURNS trigger
LANGUAGE plpgsql AS $fn$
BEGIN
    RAISE EXCEPTION USING
        MESSAGE = 'audit table ' || TG_TABLE_NAME || ' is append-only; ' || TG_OP || ' is not allowed',
        ERRCODE = 'integrity_constraint_violation';
END;
$fn$
"""


def upgrade() -> None:
    op.execute(FUNCTION_SQL)
    for table in TABLES:
        op.execute(
            f"CREATE TRIGGER trg_{table}_append_only BEFORE UPDATE OR DELETE ON audit.{table} "
            f"FOR EACH ROW EXECUTE FUNCTION audit.reject_modification()"
        )
        op.execute(
            f"CREATE TRIGGER trg_{table}_no_truncate BEFORE TRUNCATE ON audit.{table} "
            f"FOR EACH STATEMENT EXECUTE FUNCTION audit.reject_modification()"
        )


def downgrade() -> None:
    for table in reversed(TABLES):
        op.execute(f"DROP TRIGGER trg_{table}_no_truncate ON audit.{table}")
        op.execute(f"DROP TRIGGER trg_{table}_append_only ON audit.{table}")
    op.execute("DROP FUNCTION audit.reject_modification()")
