"""The ten PostgreSQL schemas owned by ME009 (single source of truth)."""

PROJECT_SCHEMAS: tuple[str, ...] = (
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
)
