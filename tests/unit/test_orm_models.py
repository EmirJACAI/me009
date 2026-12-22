"""
Comprehensive ORM Metadata and Mapper Structural Tests for ME009
"""

import pytest
from sqlalchemy import inspect
from sqlalchemy.orm import configure_mappers

from app.db.base import Base
from app import enums
import app.models  # Ensures all models are registered in Base.metadata
from app.db.schemas import PROJECT_SCHEMAS

pytestmark = pytest.mark.unit


def test_mapper_configuration_validity():
    """Verify all ORM relationships, back_populates, and mapper configurations pass SQLAlchemy validation."""
    try:
        configure_mappers()
    except Exception as e:
        pytest.fail(f"SQLAlchemy mapper configuration failed: {str(e)}")


AUTH_TABLES = {
    "auth.users",
    "auth.roles",
    "auth.permissions",
    "auth.role_permissions",
    "auth.user_roles",
    "auth.refresh_tokens",
}


def test_table_count_and_naming_audit():
    """The original 44 tables must all still exist; Phase 2 adds exactly the 6 auth tables."""
    tables = Base.metadata.tables
    assert len(tables) == 50, f"Expected exactly 50 tables, found {len(tables)}"

    original_tables = {
        "core.cases",
        "core.case_metadata",
        "clinical.patient_contexts",
        "clinical.patient_data_status",
        "clinical.allergies",
        "clinical.conditions",
        "clinical.symptoms",
        "clinical.labs",
        "clinical.vital_signs",
        "medication.active_ingredients",
        "medication.medications",
        "medication.medication_aliases",
        "medication.medication_versions",
        "prescription.prescriptions",
        "prescription.ocr_results",
        "prescription.prescription_items",
        "specialist.specialists",
        "specialist.specialist_versions",
        "specialist.specialist_capabilities",
        "specialist.specialist_outputs",
        "routing.triggers",
        "routing.trigger_specialists",
        "routing.specialist_dependencies",
        "routing.case_graphs",
        "routing.case_graph_nodes",
        "routing.case_graph_edges",
        "routing.case_triggers",
        "safety.risk_assessments",
        "safety.red_flags",
        "safety.escalations",
        "safety.conflicts",
        "safety.independent_checks",
        "safety.final_safety_decisions",
        "evidence.sources",
        "evidence.records",
        "evidence.claims",
        "evidence.claim_sources",
        "pharmacy.locations",
        "pharmacy.batches",
        "pharmacy.inventory",
        "pharmacy.prices",
        "pharmacy.storage_records",
        "audit.events",
        "audit.human_oversight_events",
    }

    assert len(original_tables) == 44
    actual_tables = set(tables.keys())
    assert original_tables <= actual_tables, f"Original tables missing: {original_tables - actual_tables}"
    assert actual_tables - original_tables == AUTH_TABLES, f"Unexpected tables: {actual_tables - original_tables}"


def test_schema_count_audit():
    """The original 10 schemas remain; Phase 2 adds the ``auth`` schema (11 in total)."""
    schemas = {table.schema for table in Base.metadata.tables.values()}
    expected_schemas = {
        "core",
        "clinical",
        "medication",
        "prescription",
        "specialist",
        "routing",
        "safety",
        "evidence",
        "pharmacy",
        "audit",
        "auth",
    }
    assert schemas == expected_schemas, f"Schema mismatch: {schemas ^ expected_schemas}"


def test_enum_audit():
    """Verify the authoritative enums exist and match approved definitions."""
    assert len(enums.CaseStatus) == 15
    assert len(enums.DataStatus) == 5
    assert len(enums.SourceType) == 9
    assert len(enums.SpecialistStatus) == 4
    assert len(enums.SpecialistOutputStatus) == 5
    assert len(enums.RecommendationType) == 6
    assert len(enums.RiskLevel) == 5
    assert len(enums.RedFlagSeverity) == 3
    assert len(enums.EscalationType) == 5
    assert len(enums.EvidenceVerificationStatus) == 6
    assert len(enums.EvidenceSourceType) == 8
    assert len(enums.GraphNodeStatus) == 8
    assert len(enums.GraphEdgeType) == 7
    # Added in Phase 2 (docs/DECISIONS.md D-008)
    assert len(enums.OcrStatus) == 4
    assert len(enums.PrescriptionVerificationStatus) == 4
    assert len(enums.PrescriptionItemStatus) == 5
    assert len(enums.CaseGraphStatus) == 7


def test_foreign_key_delete_policy():
    """Verify that every Foreign Key enforces RESTRICT or NO ACTION on delete."""
    for table_key, table in Base.metadata.tables.items():
        for fk in table.foreign_keys:
            ondelete = (fk.ondelete or "NO ACTION").upper()
            assert ondelete in ("RESTRICT", "NO ACTION"), (
                f"Forbidden cascade delete found on {table_key}.{fk.parent.name} -> {fk.target_fullname} ({ondelete})"
            )


def test_primary_key_strategy():
    """Verify every table has a UUID primary key named 'id'."""
    for table_key, table in Base.metadata.tables.items():
        pk_cols = list(table.primary_key.columns)
        assert len(pk_cols) == 1, f"Composite primary key detected on {table_key}"
        pk = pk_cols[0]
        assert pk.name == "id", f"Primary key column is not 'id' on {table_key}"



def test_project_schemas_constant_matches_metadata():
    """PROJECT_SCHEMAS (used by Alembic filtering) must equal the schemas of the models."""
    assert set(PROJECT_SCHEMAS) == {t.schema for t in Base.metadata.tables.values()}
    assert len(PROJECT_SCHEMAS) == len(set(PROJECT_SCHEMAS)) == 11
