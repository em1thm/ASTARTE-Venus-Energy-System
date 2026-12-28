# ASTARTE | A 60-day energy budget for a Venus rover

What should a rover do when it loses half its power sources? In this model, stopping all movement after a day-20 failure preserves **49.1%** of the surviving source's charge. Checking the energy reserve before each drive allows **27 additional driving days**, leaving **20.3%**. Both policies deliver the required daily services for 60 days. The second finishes close to the assumed 20% reserve.

[2022 NASA Space Apps submission](https://2022.spaceappschallenge.org/challenges/2022-challenges/exploring-venus/teams/team-aldebaran/) · [Model assumptions](engineering/07-electrochemical-model.md) · [120 policy runs](simulation/fault_timing.csv)

## From the team concept to a testable question

I led Team Aldebaran, a six-person team, in the 2022 NASA Space Apps Challenge. Our energy-storage concept reached global judging as a Global Nominee. The 2026 study revisits the concept through network connectivity, charge inventory and electrical limits.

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

Python 3.10+ with the standard library. The last three commands regenerate the CSV files.

~~~sh
python -m unittest discover -s simulation -p "test_*.py"
python simulation/mechanoron_v03.py simulation/mechanoron_v03_results.csv
python simulation/fault_timing.py
python simulation/reserve_study.py
~~~

[Daily records](simulation/mechanoron_v03_results.csv) · [Failure experiment](simulation/fault_timing.py) · [Thermal analysis](engineering/03-thermal-analysis.md) · [Mechanical screening](engineering/04-mechanical-analysis.md)

The cell parameters are hypotheses. Equal load sharing, simplified network reachability and assumed losses limit the results. The next priority is to compare the assumed discharge curve and current limit with temperature-specific cell measurements before selecting hardware.
