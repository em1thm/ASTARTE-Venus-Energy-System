"""Replay the same drive requests under energy and current constraints."""
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import capacity_replay as c
from capacity_replay import m

# Only requests after loss change. Each window includes ten minutes of housekeeping.
MODES = {'full': (75.0, 10), 'short': (75.0, 5), 'spread': (37.5, 10)}
LIMITS = (1.0, 1.3, 2.0)
CAPACITIES = (16, 20)


@dataclass(frozen=True)
class Slot:
    soc: float
    status: str
    heat_wh: float = 0.0


def step(p, soc, sources, bus_w, hours):
    """Evaluate a whole slot at its starting SOC, following capacity_replay."""
    terminal_w = bus_w / (sources * p.path_efficiency)
    point = m.electrical_point(p, soc, terminal_w)
    if point is None:
        return Slot(soc, 'electrical')
    after = soc - point['current_a'] * hours / p.source_capacity_ah
    if after < p.reserve_soc - 1e-10:
        return Slot(soc, 'reserve')
    return Slot(after, 'ok', point['ohmic_w'] * hours * sources)


def slot(p, soc, sources, bus_w, hours, parts=1):
    """Refine the electrical evaluation while keeping the whole slot transactional."""
    heat = 0.0
    initial = soc
    for _ in range(parts):
        r = step(p, soc, sources, bus_w, hours/parts)
        if r.status != 'ok':
            return Slot(initial, r.status)
        soc = r.soc
        heat += r.heat_wh
    return Slot(soc, 'ok', heat)


def replay(day_lost, capacity, limit, mode, parts=1):
    if not isinstance(parts, int) or parts < 1:
        raise ValueError('Expected at least one substep')
    if mode not in MODES or not 1 <= day_lost <= m.DAYS:
        raise ValueError('Invalid drive strategy or loss date')
    commands = c.requests('nominal', day_lost)
    p = m.CellAssumptions(parallel_strings_per_source=3, capacity_ah_per_cell=capacity,
                          max_current_a_per_string=limit)
    soc = 1.0
    full_days = completed = before = 0
    energy = heat = 0.0
    missed = None
    service = []
    rejected = dict(electrical=0, reserve=0, mandatory=0)
    for day, request in enumerate(commands, 1):
        lost = day >= day_lost
        sources = 1 if lost else 2
        soc *= 1 - p.daily_self_discharge
        served = True
        for w, hours in c.REQUIRED:
            result = slot(p, soc, sources, w, hours, parts)
            soc = result.soc
            served &= result.status == 'ok'

        idle = m.MOBILITY_H
        if request and served:
            watts, minutes = MODES[mode if lost else 'full']
            duration = minutes/60
            result = slot(p, soc, sources, m.HOUSEKEEPING_W + watts, duration, parts)
            if result.status == 'ok':
                soc = result.soc
                idle -= duration
                if lost:
                    completed += 1
                    energy += watts*duration
                    heat += result.heat_wh
                else:
                    before += 1
            elif lost:
                rejected[result.status] += 1
        elif request and lost:
            rejected['mandatory'] += 1

        # All unoccupied minutes still draw housekeeping power.
        if idle > 0:
            fallback = slot(p, soc, sources, m.HOUSEKEEPING_W, idle, parts)
            soc = fallback.soc
            served &= fallback.status == 'ok'
        service.append('1' if served else '0')
        if served:
            full_days += 1
        elif missed is None:
            missed = day
    return dict(loss_day=day_lost, capacity_ah=capacity, limit_a=limit, mode=mode,
                full_days=full_days, first_missed=missed, pre_completed=before,
                post_requested=sum(commands[day_lost-1:]), post_completed=completed,
                post_electrical=rejected['electrical'], post_reserve=rejected['reserve'],
                post_blocked_by_service=rejected['mandatory'], post_drive_wh=energy,
                post_drive_slot_heat_wh=round(heat, 6), final_soc=round(soc, 9), service_by_day=''.join(service))


def refinement():
    for parts in (1, 4, 16, 64):
        for mode in MODES:
            yield dict(substeps=parts, **replay(20, 16, 2.0, mode, parts))


def study():
    for day in range(1, m.DAYS+1):
        for capacity in CAPACITIES:
            for limit in LIMITS:
                for mode in MODES:
                    yield replay(day, capacity, limit, mode)


def summary(rows):
    for cap in CAPACITIES:
        for limit in LIMITS:
            for mode in MODES:
                group = [r for r in rows if (r['capacity_ah'], r['limit_a'], r['mode'])
                         == (cap, limit, mode)]
                yield dict(capacity_ah=cap, limit_a=limit, mode=mode, dates=len(group),
                           complete=sum(r['full_days'] == m.DAYS for r in group),
                           mean_post_drive_wh=round(mean(r['post_drive_wh'] for r in group), 3),
                           post_requests=sum(r['post_requested'] for r in group),
                           post_completed=sum(r['post_completed'] for r in group),
                           electrical_rejections=sum(r['post_electrical'] for r in group))


if __name__ == '__main__':
    rows = list(study())
    c.write(Path(__file__).with_suffix('.csv'), rows)
    c.write(Path(__file__).with_name('drive_refinement.csv'), list(refinement()))
    c.write(Path(__file__).with_name('drive_summary.csv'), list(summary(rows)))
