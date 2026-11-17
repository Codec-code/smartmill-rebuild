# ADR-003: Accelerometer Selection and Bandwidth Constraints

* **Status:** Accepted (Pending Validation via Phase 5.9 Protocol)
* **Date:** 2026-11-12
* **Deciders:** Muduuli Christian James

## Context
We have an existing MPU6050 sensor. However, its accelerometer bandwidth is limited (approx. 260 Hz max output rate). The bearing defect frequencies (BPFO/BPFI) for the 22 kW hammer mill are in the 73 Hz to 122 Hz range, and high-frequency envelope analysis typically requires capturing resonances in the 1–5 kHz range. 

## Decision
We will use the MPU6050 for initial baseline data collection (capturing motor and rotor 1×, 2×, and 3× harmonics). We will NOT make bearing-fault claims using the MPU6050. A sensor-bandwidth experiment (Phase 5.9) will be conducted to compare the MPU6050 against a higher-bandwidth sensor (e.g., ADXL345) before any bearing diagnostics are finalized.

## Consequences
* **Easier:** We can proceed with software development and structural vibration testing using the hardware already owned.
* **Harder:** Bearing diagnostics are deferred until a hardware upgrade is proven necessary and sourced. 
* **Out of scope:** High-frequency envelope analysis (>260 Hz) using the MPU6050.
* * **Pending:** The suitability of the MPU6050 for bearing diagnostics is pending the outcome of the `docs/protocols/sensor_bandwidth_experiment.md` experiment.