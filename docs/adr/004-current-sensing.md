# ADR-004: Non-Invasive Current Sensing

* **Status:** Accepted
* **Date:** 2026-11-12
* **Deciders:** Muduuli Christian James

## Context
We need to monitor the current of a 22 kW motor (rated 43.2 A, inrush ~310 A) and a 0.75 kW blower (1.8 A). Installing inline sensors on mains power is unsafe and violates our NFR-SF-002 constraint. We need a non-invasive method that can handle the dynamic range.

## Decision
We will use split-core Current Transformers (CTs). For the 22 kW feed, we will use a CT with a range of at least 60 A to handle the inrush. The signal conditioning will be evaluated between the ESP32 ADC and an external ADS1115 module, chosen based on accuracy against a calibrated clamp meter.

## Consequences
* **Easier:** Installation is safe and does not require cutting mains cables. The CTs can be clamped around the existing wires.
* **Harder:** The ESP32's built-in ADC is known to have non-linearity issues at the extremes, which may require calibration or the use of the ADS1115.
* **Out of scope:** Voltage sensing (which would require an isolated circuit) and inline shunt resistors.