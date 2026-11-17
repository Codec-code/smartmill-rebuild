# Protocol: Sensor Bandwidth Experiment (Phase 5.9)

**Purpose:** To determine if the MPU6050 accelerometer has sufficient bandwidth to detect bearing defect frequencies (and their high-frequency resonances) for the SmartMill project. 

**Background:** The MPU6050 is a low-cost MEMS sensor. Its internal low-pass filter limits its usable bandwidth (typically to around 260 Hz at a 1 kHz sampling rate). Rolling element bearing faults often excite structural resonances in the 1–5 kHz range, which are required for Envelope Analysis. If the MPU6050 cannot capture these high frequencies, we cannot make bearing-fault claims.

**Equipment Required:**
1. Test rig with a known, variable-speed motor (e.g., the 0.75 kW blower or a bench motor).
2. MPU6050 (mounted to a breakout board).
3. Reference accelerometer (piezoelectric, with a known flat frequency response up to at least 5 kHz).
4. Data acquisition system (capable of simultaneous or rapid sequential sampling at ≥ 10 kHz).
5. Mounting block (to mount both sensors as close together as possible on the same bearing housing).

**Procedure:**
1. **Mounting:** Securely bolt or glue the mounting block to the motor's drive-end bearing housing. Mount both the MPU6050 and the reference sensor to the block.
2. **Sampling:** Set the sampling rate to 10,000 Hz (10 kHz) for the reference sensor. For the MPU6050, use the highest output data rate possible (1 kHz or 2 kHz).
3. **Speed Steps:** Run the motor at three known speeds: 900 RPM (15 Hz), 1500 RPM (25 Hz), and 3000 RPM (50 Hz). 
4. **Data Capture:** For each speed, record a minimum of 10 seconds of raw data simultaneously from both sensors.
5. **Fault Injection (Optional but recommended):** If the test rig has a known bad bearing (e.g., outer race defect), run steps 2–4 again with the bad bearing installed.
6. **Frequency Sweep:** If a shaker or signal generator is available, sweep a sine wave from 50 Hz to 500 Hz and record the output from both sensors to generate a Bode plot of the MPU6050's frequency response.

**Analysis Method:**
1. Compute the FFT of the MPU6050 data and the reference sensor data.
2. Compare the amplitude of the 1×, 2×, and 3× harmonics (e.g., 25 Hz, 50 Hz, 75 Hz at 1500 RPM).
3. Compare the noise floor at high frequencies (100 Hz to 500 Hz).
4. If a bad bearing was used, compare the amplitude of the BPFO/BPFI peaks (and the envelope spectrum) between the two sensors.

**Decision Rule:**
* **Pass:** If the MPU6050 can clearly resolve peaks at 150–250 Hz, and its noise floor in this band is within 10 dB of the reference sensor, it is **acceptable** for bearing diagnostics.
* **Fail:** If the MPU6050 rolls off heavily above 100 Hz (or cannot capture 150+ Hz at all), it is **rejected** for bearing analysis. We will proceed with a higher-bandwidth sensor (e.g., ADXL345 or IIS3DWB) for that specific task.

**Reporting:** The results of this experiment must be recorded in ADR-003 (updating its status from "Accepted" to "Superseded" or "Validated") and included in Chapter 5 of the final report.