# ADR-006: Edge Node Capture File Format (.smcap)

* **Status:** Accepted
* **Date:** 2026-11-12
* **Deciders:** Muduuli Christian James

## Context
The edge node will write raw vibration bursts to an SD card in a dusty, potentially power-unstable environment. The format must be robust to corruption, self-describing (so data is meaningful years later), and readable by the Python gateway without requiring a database at the edge.

## Decision
We will use a custom binary format (`.smcap`). The structure will be:
1. Magic number (`SMCAP1`)
2. Header length (4 bytes)
3. Header JSON (UTF-8, containing git hash, RTC time, calibration, mounting position)
4. Payload (int16 little-endian interleaved axes)
5. CRC32 checksum for the entire file

## Consequences
* **Easier:** The edge node can write the file sequentially without a filesystem-heavy database. The CRC32 allows the gateway to instantly reject corrupted files caused by power loss.
* **Harder:** The data is not human-readable in a text editor; a Python reader/writer script must be written and tested.
* **Out of scope:** Storing data as plain CSV or JSON on the SD card (too large, prone to parsing errors).