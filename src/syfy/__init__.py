"""SYFY: AI-Powered Smart Medicine Dispenser Companion."""

from .alerts import KNOWN_INTERACTIONS, check_interactions, check_refill_alerts
from .companion import SYFYCompanion
from .models import AlertSeverity, CompanionAlert, DoseEvent, DoseStatus, Medication

__all__ = [
    "AlertSeverity",
    "CompanionAlert",
    "DoseEvent",
    "DoseStatus",
    "KNOWN_INTERACTIONS",
    "Medication",
    "SYFYCompanion",
    "check_interactions",
    "check_refill_alerts",
]
__version__ = "0.1.0"
