<p align="center">
  <img src="assets/banner.svg" alt="SYFY Banner" width="100%">
</p>

<h1 align="center">SYFY</h1>

<p align="center">
  <strong>AI-Powered Smart Medicine Dispenser Companion — scheduling, adherence analytics, refill tracking &amp; safety alerts.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/Domain-IoT%20%26%20HealthTech-10B981" alt="IoT & HealthTech">
  <img src="https://img.shields.io/badge/Dependencies-Zero-0EA5E9" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Tests-2%2F2%20passing-10B981" alt="Tests Passing">
  <img src="https://img.shields.io/badge/License-MIT-F59E0B" alt="MIT License">
</p>

---

## Overview

**SYFY** is the Python companion software core for a smart IoT medicine dispenser. It manages physical pill compartments, builds daily dosing schedules, tracks adherence over time, detects potential drug-drug interactions and low-stock refills, and exports structured JSON reports ready for mobile apps or caregiver dashboards.

> **Disclaimer:** The built-in interaction table is illustrative for software demonstration and prototyping. Always consult a licensed physician or pharmacist for medical advice.

## Architecture

```mermaid
flowchart LR
    M["Medications &amp; Slots\n(Compartment Config)"] --> SC["SYFYCompanion\nDaily Scheduler &amp; Stock"]
    SC --> LOG["Dose Events\nTAKEN / MISSED / SKIPPED"]
    SC --> AL["Safety Checks\nRefill &amp; Interactions"]
    LOG --> IN["Adherence Insights\n&amp; Peak Missed Hour"]
    AL --> REP["JSON Companion Report\n(App / IoT / Caregiver)"]
    IN --> REP
```

## Features

- **Dispenser Compartment Management**: prevents duplicate slot assignments and enforces positive dosages and non-negative pill counts.
- **Automated Daily Scheduling**: generates chronological `DoseEvent` schedules and queries upcoming doses within any horizon (`next_due_doses`).
- **Dispense Logging & Stock Tracking**: decrements compartment stock automatically when a dose is marked `TAKEN` and prevents dispensing from empty slots.
- **Adherence Analytics & Insights**: computes adherence percentage, identifies the peak hour for missed doses, and emits actionable reminder recommendations.
- **Safety Alerts**: flags empty compartments (`SLOT_EMPTY`), low stock (`LOW_STOCK`), and illustrative medication interactions (`DRUG_INTERACTION`).
- **Zero External Dependencies**: pure Python 3.9+ stdlib — runs cleanly on Raspberry Pi, edge gateways, or cloud APIs.

## Project Structure

```text
SYFY/
├── assets/
│   └── banner.svg          # Custom vector hero banner
├── src/
│   └── syfy/
│       ├── __init__.py     # Public API exports
│       ├── models.py       # Medication, DoseEvent, CompanionAlert, enums
│       ├── alerts.py       # Refill & drug-interaction safety checks
│       ├── companion.py    # SYFYCompanion scheduler, analytics & JSON report
│       └── cli.py          # Runnable CLI demo
├── tests/
│   └── test_syfy.py        # Unit tests
├── .gitignore
├── pyproject.toml
└── README.md
```

## Installation

```bash
git clone https://github.com/rakibdipu/SYFY.git
cd SYFY
pip install -e .
```

## Quick Start

### Python API

```python
from datetime import date, datetime, time
from syfy import DoseStatus, Medication, SYFYCompanion

today = date.today()
companion = SYFYCompanion()
companion.add_medication(
    Medication(
        med_id="m1",
        name="Metformin",
        dosage_mg=500,
        slot_number=1,
        schedule_times=[time(8, 0), time(20, 0)],
        pills_remaining=4,
        refill_threshold=5,
        with_food=True,
    )
)
companion.record_dose("m1", datetime.combine(today, time(8, 0)), DoseStatus.TAKEN)
print(companion.export_report_json(today))
```

### Command Line

```bash
PYTHONPATH=src python3 -m syfy.cli
```

## Running Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT License
