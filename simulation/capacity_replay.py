"""Separate a rover's assumed cell capacity from the hidden capacity in a replay.

Run python simulation/capacity_replay.py from the project root. Python 3.10+.
"""
import csv
from dataclasses import dataclass, asdict
from functools import lru_cache
from pathlib import Path
from statistics import mean

import mechanoron_v03 as m

# (assumed Ah per cell, planner SOC floor, suspend all drives after u5 loss)
PLANS = {
    'stop': (20, 0.20, True),
    'nominal': (20, 0.20, False),
    'larger_reserve': (20, 0.30, False),
    'matched_charge': (20, 0.36, False),
    'lower_capacity': (16, 0.20, False),
}
CAPACITIES = (14, 16, 17, 18, 19, 20)
REQUIRED = ((m.HOUSEKEEPING_W, m.IDLE_H),
            (m.HOUSEKEEPING_W + m.SCIENCE_EXTRA_W, m.SCIENCE_H),
            (m.HOUSEKEEPING_W + m.COMMS_EXTRA_W, m.COMMS_H))


@lru_cache(maxsize=None)
def requests(policy, loss_day, fade=0.001, slope=0.10):
    """Only the controller sees its own rating. Loss is observed before that day's loads."""
    rating, floor, stop = PLANS[policy]
    p = m.CellAssumptions(parallel_strings_per_source=3, capacity_ah_per_cell=rating,
                          reserve_soc=floor, daily_self_discharge=fade, ocv_soc_slope_v=slope)
    planned = m.simulate(policy, p, failed_source='u5', failure_day=loss_day,
                         suspend_mobility_after_failure=stop)
    return tuple(bool(row['mobility_ok']) for row in planned['rows'])


@dataclass(frozen=True)
class Replay:
    requested: int
    drives: int
    full_days: int
    first_missed_day: int | None
    final_soc: float


def replay(commands, loss_day, actual_ah):
    """Independent forward ledger with an ideal 20% floor interlock.

    Identical sources with equal loading have the same SOC before loss. Tracking
    the survivor therefore suffices. Failed slots consume zero charge and count
    as unserved. A rejected drive falls back to housekeeping. No catch-up.
    """
    if len(commands) != m.DAYS or not 1 <= loss_day <= m.DAYS:
        raise ValueError('Expected a full mission and a valid failure day')
    p = m.CellAssumptions(parallel_strings_per_source=3, capacity_ah_per_cell=actual_ah,
                          reserve_soc=0.20)
    soc = 1.0
    drives = full_days = 0
    first_missed = None

    def serve(watts, hours, sources):
        nonlocal soc
        point = m.electrical_point(p, soc, watts / p.path_efficiency / sources)
        if point is None:
            return False
        after = soc - point['current_a'] * hours / p.source_capacity_ah
        if after < p.reserve_soc - 1e-10:
            return False
        soc = after
        return True

    for day, drive in enumerate(commands, 1):
        sources = 2 if day < loss_day else 1
        soc *= 1 - p.daily_self_discharge
        # Evaluate every required slot, even when a previous slot failed.
        served = [serve(w, t, sources) for w, t in REQUIRED]
        if all(served) and drive and serve(m.HOUSEKEEPING_W + m.MOBILITY_EXTRA_W,
                                         m.MOBILITY_H, sources):
            drives += 1
        else:
            served.append(serve(m.HOUSEKEEPING_W, m.MOBILITY_H, sources))
        if all(served):
            full_days += 1
        elif first_missed is None:
            first_missed = day
    return Replay(sum(commands), drives, full_days, first_missed, soc)


def study():
    for day in range(1, m.DAYS + 1):
        for policy in PLANS:
            commands = requests(policy, day)
            for capacity in CAPACITIES:
                result = replay(commands, day, capacity)
                yield dict(loss_day=day, policy=policy, actual_ah=capacity, **asdict(result))


def aggregate(records):
    for capacity in CAPACITIES:
        for policy in PLANS:
            group = [r for r in records if r['actual_ah']==capacity and r['policy']==policy]
            yield dict(actual_ah=capacity, policy=policy,
                       loss_dates=len(group),
                       complete=sum(r['full_days']==m.DAYS for r in group),
                       fewest_full_days=min(r['full_days'] for r in group),
                       mean_drives=round(mean(r['drives'] for r in group), 3))


def matched_controls():
    """Do equal initial Ah allowances generate the same *commands*?"""
    for fade in (0.0, 0.001):
        for slope in (0.0, 0.10):
            gaps, changed = [], 0
            for day in range(1, m.DAYS + 1):
                a = requests('lower_capacity', day, fade, slope)
                b = requests('matched_charge', day, fade, slope)
                gaps.append(sum(a) - sum(b))
                changed += int(a != b)
            yield dict(daily_self_discharge=fade, slope_v=slope,
                       different_schedules=changed, extra_requests=sum(gaps),
                       min_gap=min(gaps), max_gap=max(gaps))


def write(path, rows):
    with path.open('w', newline='', encoding='utf-8') as stream:
        w = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    runs = list(study())
    summary = list(aggregate(runs))
    write(Path(__file__).with_suffix('.csv'), runs)
    write(Path(__file__).with_name('capacity_summary.csv'), summary)
    write(Path(__file__).with_name('matched_controls.csv'), list(matched_controls()))
    for r in runs:
        if r['loss_day']==20 and r['actual_ah'] in (16, 18, 20):
            print(r)
