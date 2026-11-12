# ADR-002: Twin Runs on Site Gateway, Not Edge Node or Cloud

* **Status:** Accepted
* **Date:** 2026-11-12
* **Deciders:** Muduuli Christian James

## Context
The system must operate in rural environments with unreliable power and intermittent 2G/3G connectivity. The twin core requires numerical libraries (numpy, scipy) and Monte Carlo propagation (10,000 draws), which are too memory- and compute-intensive for an ESP32 microcontroller. A cloud-only architecture violates the requirement for offline operation.

## Decision
The system will use a three-tier architecture:
1. **Edge Node (ESP32):** Handles strict acquisition (1 kHz sampling) and writes raw data to an SD card. No twin logic.
2. **Site Gateway (Laptop/Raspberry Pi):** Runs the Python twin core, physics engine, and detection runtime. It ingests data via SD card or local Wi-Fi.
3. **Cloud:** Optional, used only for long-term storage or SMS alerts when connectivity exists.

## Consequences
* **Easier:** The twin can perform 8,192-sample FFTs and Monte Carlo simulations in milliseconds without memory constraints. The edge node can run on a tiny battery/solar budget.
* **Harder:** The system requires an operator to physically swap SD cards or maintain a local Wi-Fi hotspot to move data from the edge node to the gateway.
* **Out of scope:** Running the full physics model directly on the microcontroller.