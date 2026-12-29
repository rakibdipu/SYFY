import json
import unittest
from datetime import date, datetime, time

from syfy import DoseStatus, Medication, SYFYCompanion


class TestSYFY(unittest.TestCase):
    def setUp(self) -> None:
        self.today = date(2026, 12, 29)
        self.companion = SYFYCompanion()
        self.companion.add_medication(
            Medication(
                med_id="m1",
                name="Warfarin",
                dosage_mg=5,
                slot_number=1,
                schedule_times=[time(8, 0)],
                pills_remaining=6,
                refill_threshold=5,
            )
        )
        self.companion.add_medication(
            Medication(
                med_id="m2",
                name="Aspirin",
                dosage_mg=75,
                slot_number=2,
                schedule_times=[time(8, 0), time(20, 0)],
                pills_remaining=2,
                refill_threshold=4,
            )
        )

    def test_duplicate_slot_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.companion.add_medication(
                Medication(
                    med_id="m3",
                    name="Vitamin C",
                    dosage_mg=500,
                    slot_number=1,
                    schedule_times=[time(9, 0)],
                    pills_remaining=10,
                )
            )

    def test_dispense_adherence_and_alerts(self) -> None:
        self.companion.record_dose("m1", datetime.combine(self.today, time(8, 0)), DoseStatus.TAKEN)
        self.companion.record_dose("m2", datetime.combine(self.today, time(8, 0)), DoseStatus.MISSED)

        self.assertEqual(self.companion.adherence_rate(), 50.0)
        codes = {a.code for a in self.companion.run_safety_checks()}
        self.assertIn("DRUG_INTERACTION", codes)
        self.assertIn("LOW_STOCK", codes)

        due = self.companion.next_due_doses(datetime.combine(self.today, time(19, 0)), horizon_hours=2)
        self.assertEqual(len(due), 1)
        self.assertEqual(due[0].med_name, "Aspirin")

        report = json.loads(self.companion.export_report_json(self.today))
        self.assertEqual(report["adherence_percent"], 50.0)
        self.assertTrue(any("08:00" in tip for tip in report["insights"]))


if __name__ == "__main__":
    unittest.main()
