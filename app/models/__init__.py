"""
Master Export for all ME009 SQLAlchemy ORM Models (50 tables in 11 schemas)
"""

from app.db.base import Base

# Auth
from app.models.auth.users import User
from app.models.auth.roles import Role
from app.models.auth.permissions import Permission
from app.models.auth.role_permissions import RolePermission
from app.models.auth.user_roles import UserRole
from app.models.auth.refresh_tokens import RefreshToken

# Core
from app.models.core.cases import Case
from app.models.core.case_metadata import CaseMetadata

# Clinical
from app.models.clinical.patient_contexts import PatientContext
from app.models.clinical.patient_data_status import PatientDataStatus
from app.models.clinical.allergies import Allergy
from app.models.clinical.conditions import MedicalCondition
from app.models.clinical.symptoms import Symptom
from app.models.clinical.labs import LabResult
from app.models.clinical.vital_signs import VitalSign

# Medication
from app.models.medication.active_ingredients import ActiveIngredient
from app.models.medication.medications import Medication
from app.models.medication.medication_aliases import MedicationAlias
from app.models.medication.medication_versions import MedicationVersion

# Prescription
from app.models.prescription.prescriptions import Prescription
from app.models.prescription.ocr_results import OCRResult
from app.models.prescription.prescription_items import PrescriptionItem

# Specialist
from app.models.specialist.specialists import Specialist
from app.models.specialist.specialist_versions import SpecialistVersion
from app.models.specialist.specialist_capabilities import SpecialistCapability
from app.models.specialist.specialist_outputs import SpecialistOutput

# Routing
from app.models.routing.triggers import Trigger
from app.models.routing.trigger_specialists import TriggerSpecialist
from app.models.routing.specialist_dependencies import SpecialistDependency
from app.models.routing.case_graphs import CaseGraph
from app.models.routing.case_graph_nodes import CaseGraphNode
from app.models.routing.case_graph_edges import CaseGraphEdge
from app.models.routing.case_triggers import CaseTrigger

# Safety
from app.models.safety.risk_assessments import RiskAssessment
from app.models.safety.red_flags import RedFlag
from app.models.safety.escalations import Escalation
from app.models.safety.conflicts import Conflict
from app.models.safety.independent_checks import IndependentCheck
from app.models.safety.final_safety_decisions import FinalSafetyDecision

# Evidence
from app.models.evidence.sources import EvidenceSource
from app.models.evidence.records import EvidenceRecord
from app.models.evidence.claims import EvidenceClaim
from app.models.evidence.claim_sources import EvidenceClaimSource

# Pharmacy
from app.models.pharmacy.locations import PharmacyLocation
from app.models.pharmacy.batches import PharmacyBatch
from app.models.pharmacy.inventory import PharmacyInventory
from app.models.pharmacy.prices import PharmacyPrice
from app.models.pharmacy.storage_records import PharmacyStorageRecord

# Audit
from app.models.audit.events import AuditEvent
from app.models.audit.human_oversight_events import HumanOversightEvent

__all__ = [
    "Base",
    # Auth
    "User",
    "Role",
    "Permission",
    "RolePermission",
    "UserRole",
    "RefreshToken",
    # Core
    "Case",
    "CaseMetadata",
    # Clinical
    "PatientContext",
    "PatientDataStatus",
    "Allergy",
    "MedicalCondition",
    "Symptom",
    "LabResult",
    "VitalSign",
    # Medication
    "ActiveIngredient",
    "Medication",
    "MedicationAlias",
    "MedicationVersion",
    # Prescription
    "Prescription",
    "OCRResult",
    "PrescriptionItem",
    # Specialist
    "Specialist",
    "SpecialistVersion",
    "SpecialistCapability",
    "SpecialistOutput",
    # Routing
    "Trigger",
    "TriggerSpecialist",
    "SpecialistDependency",
    "CaseGraph",
    "CaseGraphNode",
    "CaseGraphEdge",
    "CaseTrigger",
    # Safety
    "RiskAssessment",
    "RedFlag",
    "Escalation",
    "Conflict",
    "IndependentCheck",
    "FinalSafetyDecision",
    # Evidence
    "EvidenceSource",
    "EvidenceRecord",
    "EvidenceClaim",
    "EvidenceClaimSource",
    # Pharmacy
    "PharmacyLocation",
    "PharmacyBatch",
    "PharmacyInventory",
    "PharmacyPrice",
    "PharmacyStorageRecord",
    # Audit
    "AuditEvent",
    "HumanOversightEvent",
]

