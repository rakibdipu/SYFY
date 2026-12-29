"""Command-line demo & status runner for SYFY."""

from __future__ import annotations

from datetime import date, datetime, time

from .companion import SYFYCompanion
from .models import DoseStatus, Medication


def main() -> int:
    today = date.today()
    companion = SYFYCompanion()
    companion.add_medication(
        Medication(
            med_id="m1",
            name="Vitamin D3",
            dosage_mg=1000,
            slot_number=1,
            schedule_times=[time(8, 0)],
            pills_remaining=12,
            with_food=True,
        )
    )
    companion.add_medication(
        Medication(
            med_id="m2",
            name="Metformin",
            dosage_mg=500,
            slot_number=2,
            schedule_times=[time(8, 0), time(20, 0)],
            pills_remaining=4,
            refill_threshold=5,
            with_food=True,
        )
    )
    companion.record_dose("m1", datetime.combine(today, time(8, 0)), DoseStatus.TAKEN)
    companion.record_dose("m2", datetime.combine(today, time(8, 0)), DoseStatus.TAKEN)
    print(companion.export_report_json(today))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
