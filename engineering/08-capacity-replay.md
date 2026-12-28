# Two ways to budget 12.8 Ah

**Engineering question.** If capacity is uncertain, can increasing the reserve percentage replace planning with a smaller cell? The answer depends on how the model converts charge to voltage and how it accounts for self-discharge.

[Run the study](../simulation/capacity_replay.py) · [All schedules replayed](../simulation/capacity_replay.csv) · [Summary](../simulation/capacity_summary.csv) · [Controls](../simulation/matched_controls.csv)

## 1. Why rerun a successful plan?

The earlier [reserve study](../simulation/reserve_study.csv) gave the controller the same cell assumptions as the simulated vehicle. After loss of source u5 on day 20, a 20 Ah controller planned 46 driving days with a 20% reserve. The model finished at 20.26%. That leaves little room for an optimistic rating.

This study separates the **capacity in the planning software** from the **capacity used to deliver current**. It asks whether a schedule still serves the instruments when those numbers disagree.

1. Generate a list of 60 binary drive requests with the [V0.3 controller](../simulation/mechanoron_v03.py). There is no advance notice of the failure. Source u5 drops out before the first load on the chosen day.
2. Freeze the requests. Replay them with six simulated per-cell capacities, holding power demands, resistance, path efficiency, failure time and the 19S6P starting configuration fixed.
3. Charge each load to a separate forward ledger. For a load lasting $t$ hours, each active source supplies $P_{load}/(0.85n)$ watts, where $n$ is the surviving source count. The [electrical model](07-electrochemical-model.md) gives the current $I$. Subtract $It/(3Q_{actual})$ from the surviving source's charge fraction. Identical sources share the load equally before loss.
4. Require 24 hours of housekeeping, 30 minutes of science and 15 minutes of communications every day. A ten-minute drive adds 12.5 Wh to the 9.5 Wh daily requirement. Count a mission as complete only if all 60 days meet every required load.

The replay has a simulated protective cutoff at 20% for **every** plan. It can veto individual loads using the true simulated state, but it cannot adjust future requests. A rejected drive falls back to housekeeping. An unserved slot draws zero energy in this simplified accounting. Passive self-discharge can still push the charge fraction below 20%. Continuation after a missed slot is bookkeeping. The first missed day is the decision-relevant failure.

## 2. What happens if the available capacity is 16 Ah?

![Full service by capacity and policy](../simulation/capacity.png)

**One trace, source loss on day 20.** The reserve in the first column belongs to the planner.

| Controller | Drives requested | Drives served | Full service days | First missed day |
|---|---:|---:|---:|---:|
| Stop after loss | 19 | 19 | 60 | None |
| 20 Ah, 20% | 46 | 42 | 46 | 47 |
| 20 Ah, 30% | 36 | 35 | 56 | 57 |
| 20 Ah, 36% | 31 | 31 | 60 | None |
| 16 Ah, 20% | 32 | 32 | 60 | None |

Across all 60 loss dates at 16 Ah, the 20 Ah controller with a 30% reserve finishes just 10 missions. Both the 36% reserve and 16 Ah plans finish all 60. The latter averages 40.23 drive days against 29.50 for a blanket stop. At 14 Ah each of the two matched plans finishes only 2 missions, while stopping after loss still finishes all 60. A physical lower bound on capacity would materially change which policy to choose.

## 3. A control experiment for the mechanism

Choose 36% to hold initial usable **charge** constant per cell.

$$
20(1-0.36) = 16(1-0.20) = 12.8\ \mathrm{Ah}
$$

Three parallel strings give 38.4 Ah initially available per source in either plan. Energy depends on terminal voltage over the discharge. The fraction lost each morning also acts on the remaining charge, including the reserve. On the first morning a 0.1% loss removes 0.020 Ah from a full 20 Ah cell and 0.016 Ah from a full 16 Ah cell.

The following experiment compares **requested** drive calendars before any replay veto. A timing change counts even when the total number of drives stays the same.

| Daily fractional loss | Voltage slope in V per unit SOC | Calendars that differ out of 60 | Total drive requests, smaller-capacity plan minus matched-reserve plan |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| 0 | 0.10 | 47 | −18 |
| 0.001 | 0 | 53 | +59 |
| 0.001 | 0.10 | 53 | +41 |

With both effects switched off, equal charge allowances yield identical schedules. With voltage slope alone, a smaller cell uses a larger fraction of its capacity for the same charge draw. Its lower modelled voltage can increase current for a given power. Self-discharge pushes in the opposite direction. The reversal in the sign of the result is a reason to measure both effects before selecting a design.

## 4. Evidence and limits

- [NASA Glenn, High-Temperature Tolerant Batteries](https://ntrs.nasa.gov/api/citations/20210022385/downloads/NASA%20Battery_Projects_Nov2021.pdf#page=16) gives context for the 60-Earth-day LLISSE objective and high-temperature battery tests. The rover, load schedule and capacity grid here are independent hypotheses.
- [Incremental Contingency Planning, NASA NTRS](https://ntrs.nasa.gov/citations/20030063225) discusses rover planning under time and resource uncertainty. This study uses a simple replay experiment with one loss and a fixed sequence of requests.
- The grid has five planning rules, six possible capacities and 60 loss dates, giving **1,800 replays**. The four mechanism controls compare 60 pairs of calendars apiece. Counts describe this grid. No mission probability distribution was fitted.
- A constant capacity error stands in for an uncertain rating. Temperature transients, unequal ageing, uncertain SOC measurement and post-fault electrical transients remain open. The next useful evidence would be repeated discharge curves at the intended temperature and load profile.

## 5. Reproduce and challenge

From the repository root with Python 3.10 or later, run the first two commands. The last line redraws the figure if Matplotlib is installed.

~~~sh
python simulation/capacity_replay.py
python -m unittest discover -s simulation -p "test_*.py"
python simulation/plot_capacity.py
~~~

**Try a prediction first.** What reserve on a 20 Ah cell matches 17 Ah at a 20% floor? Derive it in Ah. Then compare both schedules with voltage slope and self-discharge disabled. Reintroduce each term separately and explain the sign of the change.

<details><summary>Check the initial allowance</summary>

17 × 0.80 = 13.6 Ah. The matching floor is 1 − 13.6/20 = 0.32. This arithmetic alone cannot determine the driving calendar.

</details>
