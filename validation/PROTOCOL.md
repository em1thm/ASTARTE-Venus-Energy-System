# ASTARTE | Physical test plan

**Status — proposed, no measured results.** These tests isolate three assumptions using a room-temperature source analogue, instrument readings and a mechanical fixture. The rover's high-temperature chemistry, pressure boundary and 60-day endurance still require dedicated facilities.

## A1. Can the terminal voltage and current be reproduced at reduced scale?

Use a supervised electronics bench, an isolated current-limited DC supply, a measured physical series resistor, a constant-power electronic load rated for low voltage, calibrated voltage and current channels and an independent power reading. Use remote voltage sense at the load or account for cable drop. Record equipment IDs, ambient conditions, ranges, calibration dates, resistor rating and the actual path resistance including leads and current sensing. A programmable battery model that directly reproduces the equation would remove the independent check.

**Boundary.** Use only lab-approved equipment within its ratings. Have the supervisor check the load's minimum operating voltage, current limit and resistor dissipation. Turn the output off for wiring changes. Stop if current limiting, unstable regulation, heating or unexpected drift occurs. Follow the [university bench guidance](https://physicslabs.colorado.edu/courses/phys-3330/resources/lab-safety/) and local lab instructions. The protocol uses no battery cells, heated enclosure or pressure equipment.

### Predict before measuring

At 50% charge, one simulated 19S3P source has 25.08 V open circuit and 0.6333 Ω effective resistance. Scale voltage by 1/5 and current by 1/10. Resistance doubles and power falls by a factor of 50. The analogue therefore uses 5.016 V open circuit and 1.2667 Ω total series resistance. Emulate one source in each run. The number of active sources only changes its share of the load.

| Emulated active sources | Load on analogue | Predicted terminal voltage | Predicted current |
|---|---:|---:|---:|
| Two sharing equally | 0.8853 W | 4.7815 V | 0.1852 A |
| One carrying the load | 1.7706 W | 4.5198 V | 0.3917 A |

The load is 75.25 W divided by 0.85, 50 and the source count. The prediction uses the higher-voltage root of `V² − Voc V + RP = 0` and `I = P/V`. The two setpoints represent the same drive request at different source counts. The expected current ratio is about 2.12.

### Measurement sequence

1. With the output isolated, verify the series path by an independent resistance measurement and check instrument zero. Log a no-load reference. Document the full wiring path and instrument burdens. Confirm regulation first using the lab's reference load.
2. Copy [measurements.csv](measurements.csv). Five blocks alternate the order of the two conditions. Restore the no-load reference and repeat the zero check before each block. Record the actual open-circuit voltage before each measurement.
3. Apply the scheduled demand. After five seconds of stable regulation, average the next ten seconds at ten samples per second or faster. Use a common timebase. Save the raw data. Log mean input power at the electronic load, voltage at its terminals, current and the recovered open-circuit voltage after removal of the load. Allow recovery before continuing.
4. Require the source within 0.025 V of nominal, path resistance within 0.020 Ω, recovery within 0.010 V, and both the load setpoint and voltage-current cross-check within 1% of nominal load power. Record faults and repeat the entire affected block after correction. Never discard a disagreement simply because it is large.
5. Calculate the voltage and current residual uncertainties as in [the measurement rule](UNCERTAINTY.md). Run `python validation/bench.py completed.csv` from the repository root. It recalculates the prediction at the measured open-circuit voltage and path resistance using the scheduled power.

**Decision.** The provisional tolerances are 0.040 V and 0.008 A, each small relative to the separation of the two predicted conditions. Require agreement on both channels in both conditions. Outside tolerance, isolate wiring loss, load bandwidth, current-channel burden and measurement timing before changing the electrical model. Passing supports the fixed-state circuit equation at these two loads. It leaves the assumed battery parameters uncalibrated.

## A2. Can the meter distinguish a small change in display bias?

Use the same bench with a calibrated reference current logger and an independent meter under test, with matched clocks. Run each of the two load levels for 60 seconds, five separate times per level, alternating order. Include a zero-current check before and after. Record [meter_log.csv](meter_log.csv) at 10 Hz or faster. Integrate each current channel by the trapezoidal rule in ampere-hours, including the endpoints. Preserve the raw traces.

For each run compute `(Ah_meter − Ah_reference)/Ah_reference`. Multiply the absolute relative error plus its expanded relative uncertainty by 0.8, the largest nominal fraction of charge used above the 20% floor. Compare with 0.001, the smallest charge-fraction shift in the [audit](README.md). If this upper bound exceeds 0.001, the ideal meter assumption is too strong for resolving that shift. Repeat the simulation with measured gain, zero offset and timing errors. Separately inject display changes into a recorded signal after digitisation and compare day-60 service decisions. A display shift and a current error are different fault mechanisms. A short trace cannot determine long-term drift.

## A3. Do the sloping seats provide the required motion?

Use an inert, room-temperature mock-up of the [seat geometry](../mechanics/SEATS.md), a translation stage and two calibrated indicators. Measure the axial motion and the component perpendicular to the contact plane independently. Use an unloaded fixture, travel stops and a freely translating beam for the one-moving-end trial. Record face angle and verify the fixed reference before each series.

- Impose a 0.4282 mm normal mismatch at each end by mechanical adjustment. Do five independent resets for two moving seats and five for one moving seat. Repeat at 0.7583 mm. Use [seats.csv](seats.csv). Stop if binding or loss of alignment occurs. Record both inward and outward readings.
- The predicted axial travel per moving seat is 0.565 or 1.130 mm in the first case and 1.000 or 2.000 mm in the second. Compare with the unrounded predictions in [the sweep](../mechanics/seats.csv). Check each layout and direction separately. Use the mean of the moving seats within a reset.
- Apply the uncertainty rule to the measured minus predicted travel with a trial tolerance of 0.050 mm. Flag binding or a reversal difference above 0.050 mm even if the average agrees. Revise the friction and guide model before using it for clearance decisions. The near-1 mm case needs a manufacturing tolerance budget. This experiment tests geometric projection under imposed displacement, leaving thermal expansion, creep and hot friction open.
