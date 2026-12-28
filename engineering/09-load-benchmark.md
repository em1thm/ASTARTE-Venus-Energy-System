# Can the cells supply ten minutes of driving?

A drive takes 12.5 Wh on top of housekeeping. A battery can have that much energy left and still drop below the controller's voltage limit when the motor starts drawing power. The first check is the current that each cell would have to sustain.

![At half charge, losing one source shifts simulated drive current from 617 to 1306 mA per cell. The reference pulse is estimated at 41.25 mA.](../simulation/load-benchmark.png)

## Where the dashed line comes from

Scherzberg and Miller describe a five-cell LiSi/FeS battery test at 465 °C. The load switches from 12,000 Ω to 160 Ω for two minutes every eight hours. The paper gives a nominal plateau of 1.32 V per cell.

[Long Life Molten Salt Battery for NASA Venus Application](https://ntrs.nasa.gov/api/citations/20230009302/downloads/Long%20Life%20Molten%20Salt%20Battery%20for%20NASA%20Venus%20Application.pdf) · NASA NTRS 20230009302 · Abstract and Experimental

For a quick reconstruction, hold the five-cell stack at 6.6 V throughout. Ohm's law gives 0.55 mA on the base load and **41.25 mA** during the pulse. The same current flows through each series cell. Three daily pulses replace six minutes of base load.

- Charge per day = 23.9 × 0.55 + 0.1 × 41.25 = **17.27 mAh**.
- Energy per cell per day ≈ 1.32 × 17.27 = **22.80 mWh**.

The dashed line is this constant-voltage calculation. Actual current through a resistor varies with terminal voltage. A discharge trace would capture that variation.

## What the rover asks of each cell

Each source has three parallel strings of 19 series cells. The regulator delivers 85% of terminal power to the load. The [electrical model](07-electrochemical-model.md) solves for current at fixed power with 0.10 Ω per cell. These are snapshots at 50% state of charge, with each phase evaluated separately.

| Phase | Daily minutes | Bus power | Two sources, mA/cell | One source, mA/cell |
|---|---:|---:|---:|---:|
| Standby | 1,385 | 0.25 W | 1.95 | 3.91 |
| Science | 30 | 2.25 W | 17.61 | 35.28 |
| Radio | 15 | 10.25 W | 80.63 | 162.27 |
| Drive | 10 | 75.25 W | 617.17 | 1,305.80 |

**Why more than double?** Losing one source halves the number of parallel strings. The surviving cells carry more current, which increases the internal voltage drop. Delivering the same power at the lower terminal voltage requires a further increase in current.

Check the one-source drive by hand. Each of the 57 cells supplies about 1.306 A at 1.189 V. Multiplying 57 × 1.306 × 1.189 × 0.85 gives approximately 75.2 W at the bus.

## Which measurement would change the plan?

At half charge the drive current is about **15 times** the reconstructed pulse current with both sources and **31.7 times** with one. The drive lasts five times as long as a single test pulse. The comparison describes absolute current scales. Cell area and capacity matter for current density and C-rate, and the test load is resistive while the simulated rover draws constant power. The pulse provides no upper current rating.

Even the radio exceeds the reference pulse. The next evidence to seek is a terminal-voltage trace for the proposed cell geometry at 465 °C under separate 15-minute radio and 10-minute drive loads, including recovery at low charge. The design decision is whether to keep radio service and shorten or defer a drive. The assumed 2 A limit and the [60-day calendars](08-capacity-replay.md) remain conditional until those data exist.

[All 24 operating points](../simulation/load_benchmark.csv) · [Calculation](../simulation/load_benchmark.py) · [Tests](../simulation/test_load_benchmark.py)

From the repository root, run `python simulation/load_benchmark.py`. The optional chart uses `python simulation/plot_benchmark.py` with Matplotlib.
