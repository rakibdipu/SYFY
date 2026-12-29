"""Domain models for the SYFY Smart Medicine Dispenser Companion."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, time
from enum import Enum
from typing import Any


class DoseStatus(str, Enum):
    SCHEDULED = "scheduled"
    TAKEN = "taken"
    SKIPPED = "skipped"
    MISSED = "missed"


class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class Medication:
    """Medication loaded into a physical dispenser compartment."""

    med_id: str
    name: str
    dosage_mg: float
    slot_number: int
    schedule_times: list[time]
    pills_remaining: int
    refill_threshold: int = 5
    with_food: bool = False
    notes: str = ""

    def __post_init__(self) -> None:
        if self.slot_number < 1:
            raise ValueError("slot_number must be >= 1.")
        if self.pills_remaining < 0:
            raise ValueError("pills_remaining cannot be negative.")
        if self.dosage_mg <= 0:
            raise ValueError("dosage_mg must be positive.")

    @property
    def needs_refill(self) -> bool:
        return self.pills_remaining <= self.refill_threshold


@dataclass(frozen=True)
class DoseEvent:
    """Recorded or scheduled dispensing event."""

    med_id: str
    med_name: str
    slot_number: int
    scheduled_at: datetime
    status: DoseStatus
    recorded_at: datetime | None = None

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["status"] = self.status.value
        payload["scheduled_at"] = self.scheduled_at.isoformat()
        payload["recorded_at"] = self.recorded_at.isoformat() if self.recorded_at else None
        return payload


@dataclass(frozen=True)
class CompanionAlert:
    """Health, refill, or interaction alert emitted by SYFY."""

    code: str
    severity: AlertSeverity
    message: str
    med_ids: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "severity": self.severity.value,
            "message": self.message,
            "med_ids": list(self.med_ids),
        }
