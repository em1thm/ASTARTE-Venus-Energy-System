# The drive on day 57

**[Follow-up audit](../validation/README.md)** · Smaller display shifts exposed eleven incomplete missions with the consistency check. Use individual bounds as the comparison baseline when offset stability is unknown.

A source fails on day 30. The remaining battery has 16 Ah cells, though the original plan assumed 20 Ah. In the [lower-power schedule](10-drive-windows.md), all 25 remaining drives run. A required load then goes unserved on day 60.

Can the rover identify a drive to skip while it still has a choice?

## Read the battery before each drive

Keep the original request dates. After losing a source, each accepted drive draws 37.5 W for ten minutes on top of housekeeping. The controller first simulates that drive and then every remaining day with just housekeeping, science and radio. If a required slot would fail, it skips today's drive and supplies housekeeping instead. It repeats the calculation on the next requested date.

In the [decision log](../simulation/service_trace.csv), the display reads 23% on day 57. The controller declines that drive. All 60 days retain service, with **24 of the 25 drives** completed after the loss.

## What can a rounded display tell us?

The surviving source starts full. Its three parallel strings share current equally. Let Q be capacity in Ah per cell and M the cumulative Ah drawn per string, with previously drawn charge multiplied by 0.999 at the start of each day. With the model's 0.1% daily self-discharge, the charge fraction on day d is

`s = 0.999^d − M / Q`

The model supplies an ideal current meter and an independent display rounded to the nearest percentage point. The display may read up to two percentage points high before rounding. The controller assumes a capacity range of 14 to 20 Ah.

1. **Single readings.** A display of 65% permits a true charge between 62.5% and 65.5%. Substitute the endpoints into the equation and retain the strongest capacity bounds seen so far.
2. **Pairs of readings.** Subtracting two display readings cancels a constant offset. The rounding errors can differ by up to one percentage point. Use that uncertainty to tighten the lower capacity estimate. Exclude saturated readings from pairs.
3. **Check for conflict.** If the paired lower estimate exceeds the upper estimate from individual readings, abandon the paired estimate for the rest of the mission. Estimate remaining charge from the individual lower bound and meter.

## Same cells, different measurements

Each row covers all 60 possible loss dates, 16 Ah cells and a 2 A current limit. The drive counts sum completed post-loss drives across those dates. Each strategy receives 1,270 requests in total.

| Decision rule | Full 60-day missions | Drives completed |
|---|---:|---:|
| Follow the original reduced-power requests | 51 / 60 | 1,265 |
| Use the rounded reading as exact | 58 / 60 | 1,257 |
| Use the history of individual bounds | 60 / 60 | 1,126 |
| Use pairs and check for conflict | 60 / 60 | 1,252 |
| Give the same forecast exact capacity and charge | 60 / 60 | 1,255 |

These rows use a rounded display with zero added offset. The last row is a reference for this particular rule. It does not establish the optimal number of drives.

## What breaks the paired estimate?

Introduce a +2 percentage point display shift on day 30. In the [second log](../simulation/service_shift.csv), the paired calculation jumps to the 20 Ah ceiling while past measurements allow at most 16.034 Ah. The controller switches to individual bounds that day. Without the check, only 51 of the 60 loss dates retain full service. With it, all 60 do.

A separate [stress test](../simulation/offset_check.csv) changes the capacities to 15, 17 and 19 Ah, introduces the offset on day 12, 43 or 55, and tests one- and two-point shifts across nine loss dates.

| Rule | Full missions | Completed post-loss drives |
|---|---:|---:|
| Individual bounds | 162 / 162 | 3,117 |
| Pairs without a conflict check | 120 / 162 | 3,342 |
| Pairs with a conflict check | 162 / 162 | 3,156 |

The check triggers in 154 of 162 cases. Individual bounds alone preserve service in the same cases and cost 39 drives across the sweep. A changing offset can escape the check when the bounds still overlap. A physical test would also need current-meter errors, initial charge uncertainty and changing capacity. Drive counts describe electrical service, with wheel torque and distance still open.

## Reproduce

From the repository root run `python simulation/service_guard.py` and `python simulation/check_offsets.py`. The main sweep covers four capacities, 60 loss dates and 17 rule/offset combinations. Each electrical slot follows the [battery model](07-electrochemical-model.md).

[Main results](../simulation/service_summary.csv) · [All 4,080 cases](../simulation/service_guard.csv) · [Controller](../simulation/service_guard.py) · [Additional cases](../simulation/check_offsets.py) · [Tests](../simulation/test_service_guard.py)
