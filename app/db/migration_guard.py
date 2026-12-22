"""Safety guard that stops accidental migrations of non-test databases.

A migration may run only if the target database name ends with ``_test`` or
the operator explicitly confirms the exact database name through the
``ME009_CONFIRM_MIGRATE_DB`` environment variable.
"""

from __future__ import annotations

import os
from collections.abc import Mapping

from sqlalchemy.engine import URL, make_url

SAFE_DATABASE_SUFFIX = "_test"
CONFIRM_ENV_VAR = "ME009_CONFIRM_MIGRATE_DB"


class MigrationGuardError(RuntimeError):
    """Raised when a migration is refused by the safety guard."""


def assert_migration_allowed(
    url: str | URL,
    environ: Mapping[str, str] | None = None,
) -> None:
    environ = os.environ if environ is None else environ
    parsed = make_url(url)
    name = parsed.database

    if not name:
        raise MigrationGuardError("Refusing to migrate: no database name in the URL.")
    if name.endswith(SAFE_DATABASE_SUFFIX):
        return
    if environ.get(CONFIRM_ENV_VAR) == name:
        return

    # Never include the password in this message.
    raise MigrationGuardError(
        f"Refusing to migrate database '{name}' on host '{parsed.host}': it is not a "
        f"'*{SAFE_DATABASE_SUFFIX}' database. If this is intended, set "
        f"{CONFIRM_ENV_VAR}={name} for this command only, after taking a backup."
    )
