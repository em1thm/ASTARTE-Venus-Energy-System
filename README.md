# ASTARTE | How much can a Venus rover afford to move?

A 60-day rover has to keep its instruments running after losing a power source. The most fragile assumption in this study is how much charge the cells can actually deliver.

I led the six-member Team Aldebaran in the [2022 NASA Space Apps Challenge](https://2022.spaceappschallenge.org/challenges/2022-challenges/exploring-venus/teams/team-aldebaran/). The team reached global judging as a Global Nominee. The 2026 redesign studies a hypothetical rover through electrical modelling and simulated failures.

[Capacity experiment](engineering/08-capacity-replay.md) · [Electrical model](engineering/07-electrochemical-model.md) · [Mechanical design](engineering/04-mechanical-analysis.md) · [Thermal analysis](engineering/03-thermal-analysis.md)

[Technical audit](validation/README.md) · [Physical test plan](validation/PROTOCOL.md) · [Blank measurement sheet](validation/measurements.csv)

**[The drive on day 57](engineering/11-service-guard.md)** · A rounded charge display and a current meter help the rover choose which drive to skip. With a source lost on day 30 and 16 Ah cells, skipping one of the remaining 25 drives preserves the last day of science and radio service.

## Five minutes at 75 W or ten at 37.5 W?

Both drives request 6.25 Wh. With 16 Ah cells and a 2 A limit, the lower-power schedule keeps all required services running for 51 of 60 simulated source-loss dates. The shorter drive does so for 38.

[Compare equal-energy drives](engineering/10-drive-windows.md) · [Offline mission viewer](simulation/drive_viewer.html)

## Can the cells supply ten minutes of driving?

At half charge, a 75.25 W drive asks each cell for **0.617 A** with two sources and **1.306 A** with one. Losing half the parallel strings also lowers terminal voltage. A published five-cell test gives a useful reference for the size and duration of the current pulse.

[Compare the four rover loads with the test protocol](engineering/09-load-benchmark.md) · [24 operating points](simulation/load_benchmark.csv)

## What holds the battery carrier in place?

The two support beams touch the inside of a 60-face cover at room temperature. Under the assumed expansion mismatch at 465 °C, changing the mounting reference shifts the predicted interference from 0.43 to 0.76 mm. The cover and the historical spherical pressure model have different geometries.

![Cold section and thermal fit](mechanics/section.png)

[Inspect the STEP geometry, mounting assumptions and 48 cases](mechanics/README.md)

**[How much travel does the mount need?](mechanics/SEATS.md)** The sloping beam ends turn 0.428 mm of normal interference into 0.565 mm of axial travel per seat. With only one mobile end the stroke doubles, provided the carrier allows the beam to shift.

## Can a larger reserve compensate for an optimistic battery rating?

A plan based on 20 Ah promises 46 driving days after a day-20 source loss. Replay those commands with 16 Ah cells and the first mandatory load goes unserved on day 47. Planning around 16 Ah instead preserves all 60 service days and allows 32 drives. Stopping at the fault allows 19.

![Results of 1800 synthetic mission replays](simulation/capacity.png)

**The comparison that changed the design question.** A 20 Ah cell at a 36% reserve and a 16 Ah cell at a 20% reserve each start with 12.8 usable ampere-hours. Their planned drive calendars differ for 53 of 60 possible loss dates. Setting both self-discharge and the voltage slope to zero removes the difference. At 14 Ah both plans complete just 2 of 60 cases.

[Inspect the controls and assumptions](engineering/08-capacity-replay.md) · [Replay code](simulation/capacity_replay.py) · [Results by capacity](simulation/capacity_summary.csv)

## Earlier experiments with the battery rating known

![Driving days by source failure day for two policies](simulation/fault-timing.png)

## What changes with the failure date?

The experiment removes source u5 before the first load of each possible failure day. Each of two sources starts with three parallel strings of 19 series cells. The model assumes a 2 A limit per string and 85% path efficiency. Daily critical loads require 9.5 Wh. Ten minutes of driving add 12.5 Wh.

| First day without u5 | Stop driving on failure | Check reserve before each drive |
|---|---:|---:|
| 1 | 0 drive days | 30 drive days |
| 20 | 19 | 46 |
| 37 | 36 | 60 |
| 60 | 59 | 60 |

Across these 120 synthetic runs, all 60 days of housekeeping, science and communications were completed. Day 37 is the earliest failure that still permits every drive under the reserve rule. A different load schedule or cell model could shift that boundary.

## How much does the reserve setting matter?

The [reserve sweep](simulation/reserve_study.csv) holds the cell model, failure timing and load schedule fixed across three reserve settings. It uses the reserve-check policy for all 180 runs.

| Floor | Driving days if u5 fails on day 20 | Charge remaining | Earliest failure allowing all 60 drives |
|---|---:|---:|---:|
| 20% | 46 | 20.26% | Day 37 |
| 25% | 41 | 25.71% | Day 42 |
| 30% | 36 | 31.08% | Day 47 |

For a day-20 loss, each five-point increase costs five driving days in the sampled cases. Required services still run for all 60 days. The decision depends on how much confidence the team has in its cell estimates. The 20% run ends only 0.26 percentage points above the floor, so uncertain capacity deserves a separate test before choosing a reserve.

## Baseline and checks

With both sources available, the 19S6P reference run delivers 1,320 Wh over 60 days and ends near 43.5% charge. The 19S4P case at 2 A supports 55 driving days. Reducing its current limit to 0.70 A blocks every drive even though charge remains. Current capability and stored energy constrain different parts of this mission.

A regression test checks the final ten minutes of housekeeping when driving is skipped. A day counts as complete only after all required loads have been served.

## Reproduce from the repository root

Python 3.10+ with the standard library. The scripts regenerate the CSV files. Figure scripts are optional and use Matplotlib.

~~~sh
python -m unittest discover -s simulation -p "test_*.py"
python simulation/mechanoron_v03.py simulation/mechanoron_v03_results.csv
python simulation/fault_timing.py
python simulation/reserve_study.py
python simulation/capacity_replay.py
python simulation/load_benchmark.py
python simulation/drive_windows.py
python simulation/build_drive_viewer.py
python simulation/service_guard.py
python simulation/check_offsets.py
~~~

[Daily records](simulation/mechanoron_v03_results.csv) · [Failure experiment](simulation/fault_timing.py) · [Thermal analysis](engineering/03-thermal-analysis.md) · [Mechanical screening](engineering/04-mechanical-analysis.md)

The cell parameters are hypotheses. Equal load sharing, simplified network reachability and assumed losses limit the results. The next hardware priority is to compare the assumed discharge curve and current limit with temperature-specific cell measurements before selecting hardware.

## Project record

The original team concept dates to 2022. The December 2026 simulation extensions, CAD interface studies, tests, plots and documentation were developed with AI assistance. All results above are computational. The repository separates the model inputs, controller decisions and replay outcomes so the assumptions can be challenged independently.
