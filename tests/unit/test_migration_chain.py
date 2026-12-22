"""The migration chain is linear and in the reviewed order."""

import pytest
from alembic.script import ScriptDirectory

pytestmark = pytest.mark.unit

EXPECTED_CHAIN = [
    "1a15e51c02d0",
    "7f5551010cd2",
    "p2a_server_defaults",
    "p2b_numeric_date_checks",
    "p2c_indexes",
    "p2d_enums",
    "p2e_auth",
    "p2f_audit_append_only",
]


def test_single_head_and_expected_order(alembic_config):
    script = ScriptDirectory.from_config(alembic_config())
    assert script.get_heads() == [EXPECTED_CHAIN[-1]]
    chain = [rev.revision for rev in script.walk_revisions()][::-1]
    assert chain == EXPECTED_CHAIN


def test_every_revision_has_a_downgrade(alembic_config):
    script = ScriptDirectory.from_config(alembic_config())
    for rev in script.walk_revisions():
        assert callable(getattr(rev.module, "downgrade", None)), rev.revision
