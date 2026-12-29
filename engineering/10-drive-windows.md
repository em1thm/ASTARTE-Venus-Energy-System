# Five minutes at 75 W or ten at 37.5 W?

Both requests deliver 6.25 Wh to the drive if accepted. The current through the cells depends on how quickly the motor draws that energy. Can that difference affect the radio and instruments several weeks later?

![At 16 Ah and a 2 A limit, 10, 38 and 51 of 60 loss dates preserve all required loads for full, short and lower-power drives.](../simulation/drive-windows.png)

[Open the interactive file on GitHub](../simulation/drive_viewer.html) · Choose **Download raw file** and open the saved HTML in a browser. All cases are embedded. Try day 20, 16 Ah and 2 A, then switch to 1 A.

## One source fails before day 20's loads

The controller assumes 20 Ah per cell. Each cell actually has 16 Ah in this replay. Before the failure the rover completes 19 drives. The same calendar then requests another 27. With a 2 A per-string limit, the outcome depends on how those requests are delivered.

| After the loss | Drives completed | Drive energy | Cell heat during drives | Full service days | First missed load |
|---|---:|---:|---:|---:|---|
| 75 W for 10 min | 23 / 27 | 287.50 Wh | 37.19 Wh | 46 | Day 47 |
| 75 W for 5 min | 27 / 27 | 168.75 Wh | 21.70 Wh | 59 | Day 60 |
| 37.5 W for 10 min | 27 / 27 | 168.75 Wh | 9.76 Wh | 60 | None |

The last two rows deliver the same drive energy on exactly the same dates. The lower-power schedule produces **11.94 Wh less resistive heat** in the model's cells during those drives. The short schedule still has to supply housekeeping for the other five minutes. Heat here is the integrated electrical loss in the active cells while driving. It excludes the rest of the day and says nothing about cell temperature without a thermal model.

**A check by hand.** For a fixed voltage, halving power halves current. Doubling duration then gives (½)² × 2 = ½ of the original resistive energy loss. The simulation gives 9.76 / 21.70 ≈ 0.45. Voltage drops with current in the [electrical model](07-electrochemical-model.md) and changes as the cells discharge.

**Try the 1 A limit.** Both 75 W options have all 27 post-loss requests rejected electrically. A five-minute drive still draws the full initial current. The 37.5 W option completes all 27 in this case. This is a hypothetical current limit. The [published battery comparison](09-load-benchmark.md) explains which cell measurements would constrain it.

## A check across loss dates

Repeat the loss on each day from 1 to 60. With 16 Ah and 2 A, the short option preserves all mandatory loads on 38 dates and the lower-power option on 51. Both schedules can still miss loads. With 20 Ah and 2 A, all three preserve service on all 60 dates. The full option then delivers twice the post-loss mobility energy of each alternative.

The plot counts full missions. Each square changes the failure date. In the interactive file, each square follows one day within a selected mission. The failure dates are a sweep with no assigned probabilities.

## Reproduction and limits

- Hold the [20 Ah controller](08-capacity-replay.md) and its requested dates fixed within each comparison. Change the drive command only after the fault. All strategies include 0.25 W housekeeping throughout the 10-minute window, including rejected or shortened drives.
- Keep the daily 0.1% self-discharge, 20% discharge floor, equal sharing and 85% path efficiency. A rejected slot consumes no charge. Daily self-discharge can still take charge below the floor. A full service day covers housekeeping, science and radio.
- Sweep 60 dates × 2 actual capacities × 3 current limits × 3 commands. Subdividing each electrical slot into 1, 4, 16 and 64 parts preserves the 46, 59 and 60 service-day counts for the day-20 case above. This checks numerical sensitivity within the same model.
- The rover may need a minimum motor torque to start moving. Wheel torque, slope and speed data are needed to turn these energy schedules into distances. Equal electrical energy alone cannot establish equal progress.

[1,080 replays](../simulation/drive_windows.csv) · [Summary](../simulation/drive_summary.csv) · [Substep check](../simulation/drive_refinement.csv) · [Tests](../simulation/test_drive_windows.py)

From the repository root, run `python simulation/drive_windows.py` followed by `python simulation/build_drive_viewer.py`. The figure uses `python simulation/plot_windows.py` with Matplotlib.
