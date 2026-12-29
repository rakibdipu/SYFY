"""Refill and medication-interaction safety checks."""

from __future__ import annotations

from .models import AlertSeverity, CompanionAlert, Medication

# Lightweight illustrative interaction knowledge base (always consult a physician/pharmacist).
KNOWN_INTERACTIONS: dict[frozenset[str], str] = {
    frozenset({"warfarin", "aspirin"}): "Increased bleeding risk when combined.",
    frozenset({"warfarin", "ibuprofen"}): "NSAIDs can increase anticoagulant bleeding risk.",
    frozenset({"metformin", "cimetidine"}): "May elevate metformin plasma levels.",
    frozenset({"lisinopril", "potassium"}): "Risk of elevated potassium (hyperkalemia).",
    frozenset({"sildenafil", "nitroglycerin"}): "Severe blood pressure drop risk.",
}


def check_refill_alerts(medications: list[Medication]) -> list[CompanionAlert]:
    """Emit refill alerts for compartments at or below `refill_threshold`."""
    alerts: list[CompanionAlert] = []
    for med in medications:
        if med.pills_remaining == 0:
            alerts.append(
                CompanionAlert(
                    code="SLOT_EMPTY",
                    severity=AlertSeverity.CRITICAL,
                    message=f"Slot {med.slot_number} ({med.name}) is empty. Refill immediately.",
                    med_ids=(med.med_id,),
                )
            )
        elif med.needs_refill:
            alerts.append(
                CompanionAlert(
                    code="LOW_STOCK",
                    severity=AlertSeverity.WARNING,
                    message=(
                        f"Slot {med.slot_number} ({med.name}) has {med.pills_remaining} "
                        f"pills remaining (threshold {med.refill_threshold})."
                    ),
                    med_ids=(med.med_id,),
                )
            )
    return alerts


def check_interactions(medications: list[Medication]) -> list[CompanionAlert]:
    """Check active medications against the built-in interaction table."""
    alerts: list[CompanionAlert] = []
    by_name: dict[str, Medication] = {}
    for med in medications:
        key = med.name.strip().lower()
        by_name[key] = med

    names = sorted(by_name.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            pair = frozenset({names[i], names[j]})
            if pair in KNOWN_INTERACTIONS:
                m1, m2 = by_name[names[i]], by_name[names[j]]
                alerts.append(
                    CompanionAlert(
                        code="DRUG_INTERACTION",
                        severity=AlertSeverity.CRITICAL,
                        message=(
                            f"Potential interaction between {m1.name} and {m2.name}: "
                            f"{KNOWN_INTERACTIONS[pair]}"
                        ),
                        med_ids=(m1.med_id, m2.med_id),
                    )
                )
    return alerts
