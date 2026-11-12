# ADR-005: Vibration Standard and Mounting Classification

* **Status:** Accepted
* **Date:** 2026-11-12
* **Deciders:** Muduuli Christian James

## Context
The earlier prototype used the withdrawn ISO 10816 standard with thresholds of 4/7/11 mm/s. The machines at Reference Site A fall into Group 2 (15–300 kW, shaft height 160–315 mm). We need to set accurate Stage 0 alert thresholds.

## Decision
We will adopt ISO 20816-3 for vibration severity. Because the mill base sits on wooden packing (suspected flexible) while the motor is bolted to steel (suspected rigid), the exact zone thresholds will be applied per machine after inspection:
* Rigid: 1.4 / 2.8 / 4.5 mm/s (A/B, B/C, C/D)
* Flexible: 2.3 / 4.5 / 7.1 mm/s (A/B, B/C, C/D)

## Consequences
* **Easier:** Alerts will be triggered earlier and more accurately, preventing the delayed detection seen in the old prototype. 
* **Harder:** We must physically inspect and record the mounting class for each machine before finalizing the Stage 0 rules.
* **Out of scope:** The withdrawn ISO 10816 thresholds and the 4/7/11 mm/s values.