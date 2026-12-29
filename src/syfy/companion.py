"""High-level SYFY companion orchestrator for scheduling, dispensing & insights."""

from __future__ import annotations

import json
from collections import Counter
from datetime import date, datetime, timedelta
from typing import Any, Optional

from .alerts import check_interactions, check_refill_alerts
from .models import CompanionAlert, DoseEvent, DoseStatus, Medication


class SYFYCompanion:
    """Smart Medicine Dispenser Companion controller."""

    def __init__(self) -> None:
        self._medications: dict[str, Medication] = {}
        self._events: list[DoseEvent] = []

    def add_medication(self, med: Medication) -> Medication:
        for existing in self._medications.values():
            if existing.slot_number == med.slot_number and existing.med_id != med.med_id:
                raise ValueError(
                    f"Dispenser slot {med.slot_number} is already assigned to {existing.name}."
                )
        self._medications[med.med_id] = med
        return med

    def daily_schedule(self, target_date: date) -> list[DoseEvent]:
        """Generate ordered dose events for a given calendar date."""
        events: list[DoseEvent] = []
        for med in self._medications.values():
            for sched_time in med.schedule_times:
                events.append(
                    DoseEvent(
                        med_id=med.med_id,
                        med_name=med.name,
                        slot_number=med.slot_number,
                        scheduled_at=datetime.combine(target_date, sched_time),
                        status=DoseStatus.SCHEDULED,
                    )
                )
        events.sort(key=lambda e: (e.scheduled_at, e.slot_number))
        return events

    def record_dose(
        self,
        med_id: str,
        scheduled_at: datetime,
        status: DoseStatus = DoseStatus.TAKEN,
        recorded_at: Optional[datetime] = None,
    ) -> DoseEvent:
        """Record a taken, missed, or skipped dose and decrement stock when taken."""
        if med_id not in self._medications:
            raise KeyError(f"Unknown medication ID: {med_id!r}")
        med = self._medications[med_id]
        if status == DoseStatus.TAKEN:
            if med.pills_remaining <= 0:
                raise ValueError(f"Cannot dispense {med.name}: compartment is empty.")
            med.pills_remaining -= 1

        event = DoseEvent(
            med_id=med.med_id,
            med_name=med.name,
            slot_number=med.slot_number,
            scheduled_at=scheduled_at,
            status=status,
            recorded_at=recorded_at or scheduled_at,
        )
        self._events.append(event)
        return event

    def adherence_rate(self) -> float:
        """Return percentage of logged doses marked as `TAKEN`."""
        relevant = [
            e
            for e in self._events
            if e.status in {DoseStatus.TAKEN, DoseStatus.MISSED, DoseStatus.SKIPPED}
        ]
        if not relevant:
            return 100.0
        taken = sum(1 for e in relevant if e.status == DoseStatus.TAKEN)
        return round((taken / len(relevant)) * 100.0, 2)

    def run_safety_checks(self) -> list[CompanionAlert]:
        """Run both refill and drug-interaction checks across loaded slots."""
        meds = list(self._medications.values())
        return check_interactions(meds) + check_refill_alerts(meds)

    def insights(self) -> list[str]:
        """Generate actionable adherence & timing insights from recorded history."""
        tips: list[str] = []
        rate = self.adherence_rate()
        if rate >= 90.0:
            tips.append(f"Great consistency: {rate:.1f}% dose adherence.")
        elif rate >= 70.0:
            tips.append(f"Moderate adherence ({rate:.1f}%). Consider enabling reminder snoozes.")
        else:
            tips.append(
                f"Low adherence ({rate:.1f}%). Review dose times with your caregiver or physician."
            )

        missed_hours = Counter(
            e.scheduled_at.hour
            for e in self._events
            if e.status == DoseStatus.MISSED
        )
        if missed_hours:
            peak_hour, count = missed_hours.most_common(1)[0]
            tips.append(
                f"Most missed doses occur around {peak_hour:02d}:00 ({count}x). "
                "Shifting the reminder window may improve adherence."
            )

        for alert in self.run_safety_checks():
            tips.append(f"[{alert.severity.value.upper()}] {alert.message}")
        return tips

    def next_due_doses(self, now: datetime, horizon_hours: float = 12.0) -> list[DoseEvent]:
        """List scheduled doses due between `now` and `now + horizon_hours`."""
        end = now + timedelta(hours=horizon_hours)
        candidates = self.daily_schedule(now.date())
        if end.date() != now.date():
            candidates.extend(self.daily_schedule(end.date()))
        return [e for e in candidates if now <= e.scheduled_at <= end]

    def export_report_json(self, target_date: date) -> str:
        """Export a complete companion status report as formatted JSON."""
        payload: dict[str, Any] = {
            "date": target_date.isoformat(),
            "adherence_percent": self.adherence_rate(),
            "schedule": [e.to_dict() for e in self.daily_schedule(target_date)],
            "alerts": [a.to_dict() for a in self.run_safety_checks()],
            "insights": self.insights(),
        }
        return json.dumps(payload, indent=2)
