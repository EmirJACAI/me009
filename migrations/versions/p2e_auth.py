"""phase 2e: authentication schema and traceability links

New schema ``auth``: users, roles, permissions, role_permissions, user_roles, refresh_tokens
(docs/DECISIONS.md D-010). Nullable FK columns link existing tables to users (D-011):
core.cases.created_by_user_id, audit.events.actor_user_id, audit.human_oversight_events.actor_user_id.
No role/permission rows are seeded. Downgrade drops the auth tables and the three link columns
(auth data is lost by definition; nothing else is touched).

Revision ID: p2e_auth
Revises: p2d_enums
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "p2e_auth"
down_revision = "p2d_enums"
branch_labels = None
depends_on = None

UUID = postgresql.UUID(as_uuid=True)
NOW = sa.text("now()")
NEW_UUID = sa.text("gen_random_uuid()")

# (table, schema, column, index name, fk name)
LINKS = (
    ("cases", "core", "created_by_user_id", "ix_cases_created_by_user_id", "fk_cases_created_by_user_id_users"),
    ("events", "audit", "actor_user_id", "ix_events_actor_user_id", "fk_events_actor_user_id_users"),
    ("human_oversight_events", "audit", "actor_user_id", "ix_human_oversight_events_actor_user_id",
     "fk_human_oversight_events_actor_user_id_users"),
)


def _id_column() -> sa.Column:
    return sa.Column("id", UUID, server_default=NEW_UUID, nullable=False)


def _created_at() -> sa.Column:
    return sa.Column("created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False)


def upgrade() -> None:
    op.execute('CREATE SCHEMA "auth"')

    op.create_table(
        "users",
        _id_column(),
        sa.Column("username", sa.String(length=64), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("must_change_password", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("failed_login_attempts", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("password_changed_at", sa.DateTime(timezone=True), nullable=True),
        _created_at(),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.CheckConstraint("username = lower(username)", name="user_username_lowercase"),
        sa.CheckConstraint("char_length(username) >= 3", name="user_username_min_length"),
        sa.CheckConstraint("email IS NULL OR email = lower(email)", name="user_email_lowercase"),
        sa.CheckConstraint(r"password_hash ~ '^\$[a-z0-9-]+\$'", name="user_password_hash_phc_format"),
        sa.CheckConstraint("failed_login_attempts >= 0", name="user_failed_attempts_nonnegative"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
        sa.UniqueConstraint("username", name=op.f("uq_users_username")),
        sa.UniqueConstraint("email", name=op.f("uq_users_email")),
        schema="auth",
    )
    op.create_table(
        "roles",
        _id_column(),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_system", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        _created_at(),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.CheckConstraint("code ~ '^[a-z][a-z0-9_]*$'", name="role_code_format"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_roles")),
        sa.UniqueConstraint("code", name=op.f("uq_roles_code")),
        schema="auth",
    )
    op.create_table(
        "permissions",
        _id_column(),
        sa.Column("code", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        _created_at(),
        sa.CheckConstraint("code ~ '^[a-z][a-z0-9_]*:[a-z][a-z0-9_]*$'", name="permission_code_format"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_permissions")),
        sa.UniqueConstraint("code", name=op.f("uq_permissions_code")),
        schema="auth",
    )
    op.create_table(
        "role_permissions",
        _id_column(),
        sa.Column("role_id", UUID, nullable=False),
        sa.Column("permission_id", UUID, nullable=False),
        _created_at(),
        sa.ForeignKeyConstraint(["role_id"], ["auth.roles.id"],
                                name=op.f("fk_role_permissions_role_id_roles"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["permission_id"], ["auth.permissions.id"],
                                name=op.f("fk_role_permissions_permission_id_permissions"), ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_role_permissions")),
        sa.UniqueConstraint("role_id", "permission_id", name="uq_role_permissions_role_permission"),
        schema="auth",
    )
    op.create_index("ix_role_permissions_permission_id", "role_permissions", ["permission_id"], schema="auth")
    op.create_table(
        "user_roles",
        _id_column(),
        sa.Column("user_id", UUID, nullable=False),
        sa.Column("role_id", UUID, nullable=False),
        sa.Column("assigned_by_user_id", UUID, nullable=True),
        _created_at(),
        sa.ForeignKeyConstraint(["user_id"], ["auth.users.id"],
                                name=op.f("fk_user_roles_user_id_users"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["role_id"], ["auth.roles.id"],
                                name=op.f("fk_user_roles_role_id_roles"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["assigned_by_user_id"], ["auth.users.id"],
                                name=op.f("fk_user_roles_assigned_by_user_id_users"), ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_roles")),
        sa.UniqueConstraint("user_id", "role_id", name="uq_user_roles_user_role"),
        schema="auth",
    )
    op.create_index("ix_user_roles_role_id", "user_roles", ["role_id"], schema="auth")
    op.create_index("ix_user_roles_assigned_by_user_id", "user_roles", ["assigned_by_user_id"], schema="auth")
    op.create_table(
        "refresh_tokens",
        _id_column(),
        sa.Column("user_id", UUID, nullable=False),
        sa.Column("family_id", UUID, nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("issued_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoke_reason", sa.String(length=64), nullable=True),
        sa.CheckConstraint("token_hash ~ '^[0-9a-f]{64}$'", name="refresh_token_hash_format"),
        sa.CheckConstraint("expires_at > issued_at", name="refresh_token_expiry_after_issue"),
        sa.ForeignKeyConstraint(["user_id"], ["auth.users.id"],
                                name=op.f("fk_refresh_tokens_user_id_users"), ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_refresh_tokens")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_refresh_tokens_token_hash")),
        schema="auth",
    )
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"], schema="auth")
    op.create_index("ix_refresh_tokens_family_id", "refresh_tokens", ["family_id"], schema="auth")

    for table, schema, column, index_name, fk_name in LINKS:
        op.add_column(table, sa.Column(column, UUID, nullable=True), schema=schema)
        op.create_foreign_key(fk_name, table, "users", [column], ["id"],
                              source_schema=schema, referent_schema="auth", ondelete="RESTRICT")
        op.create_index(index_name, table, [column], schema=schema)


def downgrade() -> None:
    for table, schema, column, index_name, fk_name in reversed(LINKS):
        op.drop_index(index_name, table_name=table, schema=schema)
        op.drop_constraint(fk_name, table, schema=schema, type_="foreignkey")
        op.drop_column(table, column, schema=schema)

    op.drop_table("refresh_tokens", schema="auth")
    op.drop_table("user_roles", schema="auth")
    op.drop_table("role_permissions", schema="auth")
    op.drop_table("permissions", schema="auth")
    op.drop_table("roles", schema="auth")
    op.drop_table("users", schema="auth")
    op.execute('DROP SCHEMA "auth"')
