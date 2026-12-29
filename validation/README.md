# ASTARTE technical audit · 29 December 2026

[Physical test plan](PROTOCOL.md) · [Blank bench sheet](measurements.csv) · [Uncertainty budget](UNCERTAINTY.md) · [Recalculate](audit.py)

**Decision.** Use individual-reading bounds (`history`) as the reference when the charge display may drift. Keep the paired consistency check (`checked`) as a comparison. Its apparent advantage depends on the offset remaining sufficiently stable. Physical testing is pending.

## A missed warning at one tenth of a percentage point

The [original comparison](../engineering/11-service-guard.md) included a separate 162-case challenge with one- and two-point display shifts. All 162 passed with the consistency check. That result raised a question about smaller shifts hidden by rounding.

Consider a 14 Ah cell, a display reading high by 0.1 percentage points from day 10 and a source loss on day 13. Both rules receive 28 post-loss drive requests.

| Rule | Post-loss drives | Full service days | First missed load |
|---|---:|---:|---|
| Paired estimate with a consistency check | 15 | 59 | Day 60 |
| Individual bounds | 14 | 60 | None |

A change smaller than one display step can still shift the rounding of a particular reading. The paired estimate assumes a common bias cancels. The resulting capacity estimate can be optimistic while remaining below the historical upper limit. In this case the fallback never triggers. The last charge fraction can still exceed 20% because the simulator rejects an entire load slot that would cross the floor.

## Finer offset sweep

[Results](offset_audit.csv) cover 5 capacities × 8 shift sizes × 4 change dates × 7 loss dates for each policy. The two rules see identical inputs. The grid includes the example above and is a targeted stress test.

| Rule | Incomplete missions | Completed post-loss drives across all cases |
|---|---:|---:|
| Paired with conflict detection | 11 / 1,120 | 17,098 |
| Individual bounds | 0 / 1,120 | 16,545 |

In ten of the eleven missed cases no fallback occurs. In the remaining case a later switch cannot recover charge already spent. The individual rule gives up 553 drives across the sweep. Its assumptions include a known full start, a constant capacity between 14 and 20 Ah, an ideal charge meter, known daily loss and a nonnegative bias at most two points before rounding. Meter error and cell ageing remain open.

## Verification record

Base revision [43ff498](https://github.com/em1thm/ASTARTE-Venus-Energy-System/commit/43ff498f7fbd5368d803d8f60345228a7da689ed). The December analysis scripts were run again in a separate copy with Python 3.12.16. All 17 existing CSV outputs and the generated drive viewer matched byte for byte. The geometry uses the reduced STEP archive. The sphere in the early pressure calculation and the later faceted cover are different geometries.

| Check | Result and remaining limit |
|---|---|
| Electrical balance | All 24 operating points reconstruct delivered power from terminal voltage, per-cell current, active strings and path efficiency. The reference schedule sums to 1,320 Wh. The cell resistance and capacity remain assumptions. |
| Geometry | The 384 seat cases satisfy the displacement projection, stroke flag and residual identity. The 1 mm case is borderline given unmeasured tolerances. |
| Scheduling | Recounted the previous 486 stress rows and checked request and service accounting in 4,080 rows. The added test retains the small-shift counterexample. |
| Evidence | The [NASA study](https://ntrs.nasa.gov/citations/20230009302) provides experimental context. Its load and cell design cannot calibrate a rover's motor current or certify this pack. |

Use the commands in the [project README](../README.md) and [mechanical study](../mechanics/README.md) to rebuild the source tables. Then run from the repository root.

~~~sh
python validation/audit.py
python -m unittest discover -s simulation
python -m unittest discover -s mechanics
python -m unittest discover -s validation
~~~

These suites contain 55 simulation, 11 mechanical and 6 measurement-analysis tests. Synthetic fixtures exercise the data pipeline. The blank schedule carries no observations. The audit covers the December numerical models, their exported tables and selected earlier assumptions. Full-assembly strength, sealed-vessel qualification, hot-cell chemistry and actual mission endurance remain outside the evidence.
